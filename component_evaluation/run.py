"""Recompute selected reported results from the distributed numeric tables."""
import csv
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

import numpy as np

DATA = Path(__file__).resolve().parent / "data"


def table(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def classes(rows, reference, prediction, labels):
    outcomes = Counter((r[reference], r[prediction]) for r in rows)
    f1 = []
    for label in labels:
        correct = outcomes[label, label]
        denom = sum(n * ((y == label) + (p == label)) for (y, p), n in outcomes.items())
        f1.append(2 * correct / denom if denom else None)
    return {"n": len(rows), "correct": sum(outcomes[k, k] for k in labels),
            "macro_f1": mean(f1) if None not in f1 else None}


def screening():
    rows = table("independent_screening")
    primary = [r for r in rows if r["primary_included"] == "1"]
    if (len(rows), len(primary)) != (400, 394):
        raise ValueError("Unexpected independent-screening denominators")
    groups = {"primary": primary, "all_issued": rows}
    groups.update({name: [r for r in primary if r["stratum"] == name] for name in ("clinical", "bridge")})
    results = {}
    for name, subset in groups.items():
        perf = classes(subset, "final_decision", "prediction", ["Include", "Exclude", "Uncertain"])
        further = [r for r in subset if r["final_decision"] != "Exclude"]
        perf["warranting_further_review"] = len(further)
        perf["retained_for_further_review"] = sum(r["prediction"] != "Exclude" for r in further)
        results[name] = perf
    return results


def independent_relations():
    gold = table("independent_relations")
    by_item = {r["item_id"]: r for r in gold}
    groups = sorted({r["source_group"] for r in gold})
    samples = defaultdict(dict)
    for r in table("independent_biobert"):
        samples[int(r["split_seed"]), int(r["init_seed"])][r["item_id"]] = int(r["D"])
    if len(groups) != 23 or len(samples) != 25 or any(c.keys() != by_item.keys() for c in samples.values()):
        raise ValueError("Incomplete article or predictor coverage")
    counts = np.zeros((26, len(groups), 3), dtype=int)
    predictors = list(samples.values()) + [{r["item_id"]: int(r["cue"]) for r in gold}]
    for i, predictor in enumerate(predictors):
        for item, r in by_item.items():
            if r["gold"] == "Uncertain":
                continue
            y, p = int(r["gold"] == "Present"), predictor[item]
            counts[i, groups.index(r["source_group"])] += [y * p, (1 - y) * p, y * (1 - p)]

    def score(counts):
        tp, fp, fn = np.moveaxis(counts, -1, 0)
        return np.divide(2 * tp, 2 * tp + fp + fn)

    points = score(counts.sum(axis=1))
    draws = np.random.default_rng(20260916).integers(0, len(groups), (5000, len(groups)))
    weights = np.asarray([np.bincount(draw, minlength=len(groups)) for draw in draws])
    simulations = score(np.einsum("bg,rgc->brc", weights, counts))
    contrasts = simulations[:, :-1].mean(axis=1) - simulations[:, -1]
    if not np.isfinite(contrasts).all():
        raise ValueError("The prespecified resamples produced an undefined F1")
    return {"sentences": len(gold), "groups": len(groups), "positive_support": dict(Counter(r["gold"] for r in gold)),
            "D_f1": float(points[:-1].mean()), "cue_f1": float(points[-1]),
            "D_minus_cue": float(points[:-1].mean() - points[-1]),
            "D_minus_cue_article_cluster_interval": np.quantile(contrasts, [.025, .975]).tolist(),
            "Qwen_three_class": classes(gold, "gold", "Qwen", ["Present", "Absent", "Uncertain"])}


def sign_p(differences):
    weights = Counter({0: 1})
    for d in differences:
        if d:
            new = Counter()
            for total, n in weights.items():
                new[total + d] += n
                new[total - d] += n
            weights = new
    return sum(n for t, n in weights.items() if abs(t) >= abs(sum(differences))) / sum(weights.values())


def final_qa():
    rows = table("final_qa_ratings")
    prefs = table("final_qa_preferences")
    ix = {(r["question_id"], r["method"]): r for r in rows}
    qs = sorted({r["question_id"] for r in prefs})
    methods = sorted({r["method"] for r in rows})
    if len(qs) != 30 or len(ix) != 150 or len(methods) != 5:
        raise ValueError("Incomplete adjudicated QA material")
    raw = []
    for a, b in combinations(methods, 2):
        for field in ("correctness_1_5", "correctness_at_least_4", "hallucination_present_0_1"):
            def value(r):
                if field == "correctness_at_least_4":
                    return int(int(r["correctness_1_5"]) >= 4)
                return int(r[field])
            raw.append(sign_p([value(ix[q, a]) - value(ix[q, b]) for q in qs]))
    holm = np.maximum.accumulate(np.sort(raw) * np.arange(len(raw), 0, -1)).clip(max=1)
    return {"questions": len(qs), "answers": len(rows), "tested": len(raw), "minimum_holm_p": float(min(holm)),
            "tied_preference_questions": sum("|" in r["preferred_methods"] for r in prefs),
            "mean_correctness": {m: mean(int(ix[q, m]["correctness_1_5"]) for q in qs) for m in methods}}


def historical_judging():
    choices = table("historical_judge_preferences")
    scores = table("historical_judge_scores")
    result = []
    for repeat in ("1", "2", "3"):
        select = [r for r in choices if r["repeat"] == repeat]
        unique = [r for r in select if r["human_top_set_size"] == "1"]
        ratings = [r for r in scores if r["repeat"] == repeat]
        result.append({"repeat": int(repeat), "valid_preferences": len(select),
                       "top_set_hits": sum(int(r["selected_in_top_set"]) for r in select),
                       "unique_top_sets": len(unique), "unique_hits": sum(int(r["selected_in_top_set"]) for r in unique),
                       "scored_answers": len(ratings),
                       "hallucination_agreements": sum(r["reference_hallucination_present_0_1"] == r["judge_hallucination_present_0_1"] for r in ratings)})
    return result


def development_policies():
    tasks = {"screening": "decision", "extraction": "relation_present", "qa": "preferred_for_question_0_1", "topics": "plausible_gap_0_1"}
    result = {}
    for name, field in tasks.items():
        rows = table(f"development_{name}_policies")
        a, b = [{r["item_id"]: r[field] for r in rows if r["policy"] == policy}
                for policy in ("Rule-Sensitivity", "Rule-Specificity")]
        if a.keys() != b.keys():
            raise ValueError("Development policy inputs differ")
        result[name] = {"items": len(a), "field": field, "agreements": sum(a[k] == b[k] for k in a)}
    return result


if __name__ == "__main__":
    dev = table("development_extraction")
    performance = classes(dev, "gold", "qwen_label", ["Present", "Absent", "Uncertain"])
    results = {"independent_screening": screening(), "independent_relations": independent_relations(),
               "development_qwen_extraction": {**performance, "parseable": sum(r["qwen_label"] != "PARSE_FAILURE" for r in dev),
                                               "reference_counts": dict(Counter(r["gold"] for r in dev))},
               "final_qa": final_qa(), "historical_judge": historical_judging(),
               "deterministic_policies": development_policies()}
    print(json.dumps(results, indent=2, allow_nan=False))
