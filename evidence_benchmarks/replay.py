"""Recalculate the retrieval, answer, relation and field analyses from coded inputs."""
import argparse
import csv
import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def mcnemar(left_only, right_only):
    discordant = left_only + right_only
    lower = min(left_only, right_only)
    return min(1., 2 * sum(math.comb(discordant, k) for k in range(lower + 1)) / 2 ** discordant)


def holm(values):
    adjusted = [0.] * len(values)
    largest = 0.
    for j, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        largest = max(largest, (len(values) - j) * values[i])
        adjusted[i] = min(1., largest)
    return adjusted


def answer_analysis(data):
    design = json.loads((data / "questions.json").read_text())
    prepared = rows(data / "answers.csv")
    questions = design["order"]
    groups = design["primary_groups"]
    assert len(questions) == len(set(questions)) == 119
    assert Counter(q for group in groups for q in group) == Counter(questions)
    outcomes = {}
    conditions = defaultdict(Counter)
    for row in prepared:
        key = (row["question"], row["model"], row["ranker"])
        assert key not in outcomes
        success = int(row["success"])
        assert success == int(row["coverage"] == "3" and row["major_factual"] == "0"
                              and row["major_unsupported"] == "0" and row["refusal"] != "Full")
        outcomes[key] = success
        counts = conditions[row["role"], row["model"], row["ranker"]]
        counts["n"] += 1
        counts["success"] += success
        counts["full_refusal"] += row["refusal"] == "Full"
    assert len(outcomes) == 755
    index = {question: i for i, question in enumerate(questions)}
    group_indices = [[index[q] for q in group] for group in groups]
    contrasts = [("qwen", "community_guided", "bm25_dense_rrf"),
                 ("qwen", "community_guided", "bm25"),
                 ("qwen", "bm25_dense_rrf", "bm25"),
                 ("mistral", "community_guided", "bm25_dense_rrf")]
    comparisons = []
    for i, (model, left, right) in enumerate(contrasts):
        differences = np.array([outcomes[q, model, left] - outcomes[q, model, right] for q in questions])
        better, worse = int(sum(differences == 1)), int(sum(differences == -1))
        rng = np.random.default_rng(design["seed"] + i)
        # Group draws follow question-level draws in the frozen analysis.
        q_draw = rng.integers(len(questions), size=(10000, len(questions)))
        draws = rng.integers(len(groups), size=(10000, len(groups)))
        sums = np.array([differences[g].sum() for g in group_indices])
        sizes = np.array([len(g) for g in groups])
        paired = sums[draws].sum(1) / sizes[draws].sum(1)
        comparisons.append(dict(model=model, left=left, right=right, left_only=better, right_only=worse,
                                difference=float(differences.mean()), exact_p=mcnemar(better, worse),
                                question_ci=np.quantile(differences[q_draw].mean(1), [.025, .975]).tolist(),
                                source_group_ci=np.quantile(paired, [.025, .975]).tolist()))
    for contrast, adjusted in zip(comparisons[1:], holm([c["exact_p"] for c in comparisons[1:]])):
        contrast["holm_secondary_p"] = adjusted
    return {"group_summaries": [dict(role=k[0], model=k[1], ranker=k[2], **v)
                                for k, v in sorted(conditions.items())], "contrasts": comparisons}


def relation_analysis(data):
    selected = rows(data / "relations_random.csv")
    runs = [key for key in selected[0] if key.startswith("split")]
    predictors = runs + ["qwen"]
    families = sorted({r["family"] for r in selected})
    assert len(selected) == 189 and len(families) == 60 and len(runs) == 25
    index = {family: i for i, family in enumerate(families)}
    counts = np.zeros((len(families), len(predictors), 3), dtype=int)
    for row in selected:
        gold = int(row["human"])
        if gold < 0:
            continue
        for j, name in enumerate(predictors):
            pred = int(row[name])
            counts[index[row["family"]], j] += (gold == 1 and pred == 1,
                                                gold == 0 and pred == 1, gold == 1 and pred != 1)
    rng = np.random.default_rng(20261110)
    weights = rng.multinomial(len(families), np.full(len(families), 1 / len(families)), size=5000)
    weights = np.vstack((np.ones(len(families), dtype=int), weights))
    tp, fp, fn = np.einsum("bg,grc->brc", weights, counts).transpose(2, 0, 1)
    assert np.all(2 * tp + fp + fn > 0)
    f1 = 2 * tp / (2 * tp + fp + fn)
    biobert = f1[:, :-1].mean(axis=1)
    qwen = f1[:, -1]
    contrast = biobert - qwen
    strata = rows(data / "relation_strata.csv")
    assert len(strata) == 1711 and len({r["source_group"] for r in strata}) == 920
    coverage = {}
    for kind in ["T1", "T2", "T3", "T4", "T5"]:
        positives = [r for r in strata if r["excluded"] == "0" and r["reference"] == "Present"
                     and kind in r["human_types"].split(",")]
        coverage[kind] = {"positive_sentences": len(positives),
                          "source_groups": len({r["source_group"] for r in positives}),
                          "mean_biobert_sensitivity": sum(int(r["D_positive_of_25"]) for r in positives)
                                                     / (25 * len(positives)),
                          "qwen_sensitivity": sum(r["Qwen"] == "Present" for r in positives) / len(positives)}
    uncertain = Counter(r["Qwen"] for r in strata if r["reference"] == "Uncertain")
    return {"random_determinate": sum(int(r["human"]) >= 0 for r in selected),
            "biobert_mean_run_f1": float(biobert[0]), "qwen_f1": float(qwen[0]),
            "difference": float(contrast[0]), "source_group_ci": np.quantile(contrast[1:], [.025, .975]).tolist(),
            "type_specific_detection": coverage, "predictions_for_uncertain": uncertain}


def field_analysis(data):
    judgements = rows(data / "fields.csv")
    assert len(judgements) == len({(r["item"],r["field"]) for r in judgements}) == 992
    by_field = defaultdict(Counter)
    by_item = defaultdict(set)
    for row in judgements:
        counts = by_field[row["field"]]
        grade = row["final"]
        by_item[row["item"]].add(grade)
        counts[grade] += 1
        if row["required"] == "1":
            counts["required"] += 1
            counts["correct_when_required"] += grade == "C"
    assert len(by_item) == 124
    return {"records": len(by_item), "errors": sum("E" in x for x in by_item.values()),
            "omissions": sum("O" in x for x in by_item.values()),
            "both": sum({"E","O"}.issubset(x) for x in by_item.values()), "per_field": by_field}


def agreement(data):
    counts = defaultdict(Counter)
    for r in rows(data / "agreement_counts.csv"):
        counts[r["measure"]][r["first"],r["second"]] = int(r["count"])
    result = {}
    for measure, pairs in counts.items():
        n = sum(pairs.values())
        first, second = Counter(), Counter()
        for (a,b), count in pairs.items():
            first[a] += count
            second[b] += count
        observed = sum(count for (a,b),count in pairs.items() if a == b) / n
        expected = sum(first[k] * second[k] for k in first) / n**2
        result[measure] = {"n":n, "agreement":observed, "kappa":(observed-expected)/(1-expected) if expected<1 else None}
    return result


def other_benchmarks(data):
    article_points = json.loads((data / "article_sample_f1_points.json").read_text())
    article = {}
    with np.load(data / "article_sample_f1_draws.npz", allow_pickle=False) as draws:
        for comparator in ("cue", "qwen"):
            differences = draws["biobert_d"] - draws[comparator]
            assert differences.shape == (5000,) and np.isfinite(differences).all()
            article["d_minus_" + comparator] = {
                "difference":article_points["biobert_d"] - article_points[comparator],
                "paired_article_ci":np.quantile(differences, [.025,.975]).tolist(),
                "prespecified":comparator == "cue"}
    abstentions = defaultdict(Counter)
    for row in rows(data / "initial_qa.csv"):
        count = abstentions[row["design_answerable"]]
        count["n"] += 1
        count["abstains"] += row["abstains"] == "1"
        count["justified_abstentions"] += row["abstains"] == row["justified"] == "1"
        count["answers_scoring_at_least_four"] += row["abstains"] == "0" and int(row["correctness"]) >= 4
    records = defaultdict(Counter)
    for row in rows(data / "stored_assertions.csv"):
        count = records[row["stratum"]]
        count["n"] += 1
        count["source_match"] += row["source_match"] == "Matches"
        count["relation_supported"] += row["relation_support"] == "Supported"
    attributes=defaultdict(lambda:defaultdict(Counter))
    for row in rows(data / "stored_attributes.csv"):
        for field in "GHIJKLM":
            attributes[row["stratum"]][field][row[field]] += 1
    return {"article_sample_f1":article_points, "article_contrasts":article,
            "answer_abstention_by_design_answerability":abstentions,
            "stored_findings":records,"stored_attributes":attributes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path(__file__).parent / "data")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    ranking = args.data / "ranking_inputs"
    subprocess.run([sys.executable, str(Path(__file__).with_name("recompute_ranking.py")),
                    "--frozen",str(ranking),"--article-map",str(ranking/"article_map.json"),
                    "--out",str(args.out/"retrieval")], check=True)
    results = {"answers":answer_analysis(args.data), "relations":relation_analysis(args.data),
               "fields":field_analysis(args.data), "agreement":agreement(args.data),
               "related_benchmarks":other_benchmarks(args.data)}
    target = args.out / "results.json"
    target.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n",encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
