"""Summarise only the released examples and verify their saved results."""

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path
from statistics import mean

from export_graph import graph_text
from study_methods import normalize_doi, sha256_file


ROOT = Path(__file__).resolve().parents[1]
TABLE_KEYS = {
    "screening": "screening_id", "findings": "finding_id", "qa": "question_id",
    "retrieval": "question_id", "relations": "sentence_id", "fields": "sentence_id",
    "topics": "topic_id", "reader_tasks": "task_id", "updates": "scenario",
}
FIELD_RATINGS = ("domain", "methods", "measurement_type", "outcomes", "relation_direction",
                 "numeric_attribution", "qualifications", "source_alignment")


def read_table(name, key):
    with (ROOT / "data" / f"{name}.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(not row[key] for row in rows) or len({r[key] for r in rows}) != len(rows):
        raise ValueError(f"{name}: expected one row per identified unit")
    return rows


def retrieval_summary(qa, retrieval):
    if {(r["question_id"], r["retriever"]) for r in qa} != {
        (r["question_id"], r["retriever"]) for r in retrieval
    }:
        raise ValueError("QA and retrieval records disagree on question or retrieval method")
    measures = {key: [] for key in ("precision_lower", "precision_upper", "judged_pool_recall")}
    for row in retrieval:
        relevant = int(row["known_relevant_at_k"])
        depth = int(row["rank_depth"])
        unknown = int(row["unjudgeable_at_k"])
        pool = int(row["known_relevant_in_judged_pool"])
        calculated = (relevant / depth, (relevant + unknown) / depth, relevant / pool)
        for key, value in zip(measures, calculated):
            if not math.isclose(float(row[key]), value, abs_tol=1e-12):
                raise ValueError(f"{row['question_id']}: {key} disagrees with the counts")
            measures[key].append(value)
    return {key: round(mean(values), 6) for key, values in measures.items()}


def relation_summary(rows):
    determinate = [row for row in rows if row["human_relation"] in {"Present", "Absent"}]
    result = {}
    for key in ("qwen_prediction", "cue_prediction"):
        pairs = [(r["human_relation"] == "Present", r[key] == "Present") for r in determinate]
        tp = pairs.count((True, True))
        fp = pairs.count((False, True))
        fn = pairs.count((True, False))
        denominator = 2 * tp + fp + fn
        result[key] = {"tp": tp, "fp": fp, "fn": fn, "tn": pairs.count((False, False)),
                       "positive_f1": round(2 * tp / denominator, 6) if denominator else None}
    return {"determinate_rows": len(determinate), "by_predictor": result}


def analyse():
    t = {name: read_table(name, key) for name, key in TABLE_KEYS.items()}
    observations = t["reader_tasks"]
    reader = {}
    for kind in sorted({r["task_type"] for r in observations}):
        subset = [r for r in observations if r["task_type"] == kind]
        reader[kind] = {f: sum(int(r[f]) for r in subset) for f in
                        ("graph_assigned", "graph_correct", "table_assigned", "table_correct")}
    return {
        "sample_row_counts": {k: len(v) for k, v in t.items()},
        "screening_included_examples_by_automatic_decision": dict(Counter(r["triage_prediction"] for r in t["screening"])),
        "findings_by_source_support": dict(Counter(r["relation_support"] for r in t["findings"])),
        "findings_with_a_doi": sum(bool(normalize_doi(r["doi"])) for r in t["findings"]),
        "qa_successful_rows": sum(int(r["success"]) for r in t["qa"]),
        "retrieval_means_across_selected_rows": retrieval_summary(t["qa"], t["retrieval"]),
        "relations_on_selected_determinate_rows": relation_summary(t["relations"]),
        "field_rating_counts_across_selected_sentences": dict(Counter(r[f] for r in t["fields"] for f in FIELD_RATINGS)),
        "mean_priority_across_selected_distinct_proposals": round(mean(float(r["mean_priority_1_5"]) for r in t["topics"]), 4),
        "assigned_and_correct_counts_by_task_type": reader,
        "update_scenarios_by_index_action": dict(Counter(r["index_action"] for r in t["updates"])),
    }


def verify(result):
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, filename = line.split("  ", 1)
        path = (ROOT / filename).resolve()
        if ROOT not in path.parents or sha256_file(path) != digest:
            raise ValueError(f"Checksum mismatch: {filename}")
    expected = json.loads((ROOT / "sample_results.json").read_text(encoding="utf-8"))
    if result != expected:
        raise ValueError("Recalculated sample summaries differ from the saved results")
    rdf = graph_text(ROOT / "data/findings.csv").encode("utf-8")
    if rdf != (ROOT / "graph/findings.ttl").read_bytes():
        raise ValueError("Graph excerpt differs from the public finding links")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify file hashes, sample metrics and graph links.")
    args = parser.parse_args()
    result = analyse()
    if args.check:
        verify(result)
        print("Verified all listed sample files, sample summaries and graph links.")
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
