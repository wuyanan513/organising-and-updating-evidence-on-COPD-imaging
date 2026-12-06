from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote

import pandas as pd

from common import PROJECT_ROOT, write_json


BASE = "https://w3id.org/copd-ct-evidence/resource/"


def iri(kind: str, identifier: str) -> str:
    safe = quote(str(identifier), safe="")
    return f"<{BASE}{kind}/{safe}>"


def literal(value: object) -> str:
    text = "" if value is None else str(value)
    text = text.replace("\\", "\\\\").replace('"', '\\"')
    text = text.replace("\r", " ").replace("\n", "\\n")
    return f'"{text}"'


def values(value: object) -> list[str]:
    if value is None:
        return []
    text = str(value)
    if not text or text.lower() == "nan":
        return []
    return [item for item in text.split("|") if item]


def run() -> dict:
    articles_path = PROJECT_ROOT / "graph" / "nodes" / "articles.csv"
    findings_path = (
        PROJECT_ROOT / "graph" / "nodes" / "findings_machine_abstract.csv"
    )
    if not articles_path.exists() or not findings_path.exists():
        raise FileNotFoundError(
            "Run extract_abstract_evidence.py before building the RDF release."
        )
    articles = pd.read_csv(articles_path)
    findings = pd.read_csv(findings_path)
    release_path = PROJECT_ROOT / "graph" / "releases" / "machine_preview.ttl"
    domain_counts: Counter[str] = Counter()
    outcome_counts: Counter[str] = Counter()
    biomarker_counts: Counter[str] = Counter()
    with release_path.open("w", encoding="utf-8") as handle:
        handle.write(
            "@prefix copdkg: <https://w3id.org/copd-ct-evidence/> .\n"
            "@prefix dcterms: <http://purl.org/dc/terms/> .\n"
            "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n\n"
        )
        for _, row in articles.iterrows():
            article = iri("article", row["article_id"])
            handle.write(f"{article} a copdkg:Article ;\n")
            handle.write(f"  dcterms:title {literal(row.get('title'))} ;\n")
            if pd.notna(row.get("publication_year")):
                handle.write(
                    f'  dcterms:date "{int(float(row["publication_year"]))}"^^xsd:gYear ;\n'
                )
            handle.write(
                f"  copdkg:humanVerified \"false\"^^xsd:boolean .\n\n"
            )
        concept_written: set[tuple[str, str]] = set()
        for _, row in findings.iterrows():
            finding = iri("finding", row["finding_id"])
            article = iri("article", row["article_id"])
            span = iri("evidence-span", row["evidence_span_id"])
            handle.write(f"{finding} a copdkg:Finding ;\n")
            handle.write(f"  copdkg:supportedBy {span} ;\n")
            handle.write(f"  copdkg:direction {literal(row.get('direction'))} ;\n")
            handle.write(
                f'  copdkg:humanVerified "false"^^xsd:boolean .\n'
            )
            handle.write(f"{article} copdkg:reports {finding} .\n")
            handle.write(f"{span} a copdkg:EvidenceSpan ;\n")
            handle.write(
                f"  copdkg:sourceLocation {literal('abstract sentence ' + str(row.get('source_sentence_index')))} ;\n"
            )
            handle.write(f"  copdkg:sourceText {literal(row.get('source_text'))} .\n")
            for domain in values(row.get("imaging_domains")):
                domain_counts[domain] += 1
                concept = iri("imaging-domain", domain)
                if ("domain", domain) not in concept_written:
                    handle.write(
                        f"{concept} a copdkg:ImagingDomain ; dcterms:title {literal(domain)} .\n"
                    )
                    concept_written.add(("domain", domain))
                handle.write(f"{finding} copdkg:hasSubject {concept} .\n")
            for biomarker in values(row.get("biomarkers")):
                biomarker_counts[biomarker] += 1
                concept = iri("biomarker", biomarker)
                if ("biomarker", biomarker) not in concept_written:
                    handle.write(
                        f"{concept} a copdkg:Biomarker ; dcterms:title {literal(biomarker)} .\n"
                    )
                    concept_written.add(("biomarker", biomarker))
                handle.write(f"{finding} copdkg:hasSubject {concept} .\n")
            for outcome in values(row.get("outcomes")):
                outcome_counts[outcome] += 1
                concept = iri("outcome", outcome)
                if ("outcome", outcome) not in concept_written:
                    handle.write(
                        f"{concept} a copdkg:Outcome ; dcterms:title {literal(outcome)} .\n"
                    )
                    concept_written.add(("outcome", outcome))
                handle.write(f"{finding} copdkg:relatesTo {concept} .\n")
            handle.write("\n")
    summary = {
        "release": "machine_preview",
        "articles": int(len(articles)),
        "findings": int(len(findings)),
        "human_verified_findings": int(
            findings["human_verified"].astype(str).str.lower().eq("true").sum()
        ),
        "imaging_domain_counts": dict(domain_counts.most_common()),
        "biomarker_counts": dict(biomarker_counts.most_common()),
        "outcome_counts": dict(outcome_counts.most_common()),
        "rdf_turtle": str(release_path.relative_to(PROJECT_ROOT)),
        "release_warning": "Machine preview; not validated for clinical use.",
    }
    write_json(PROJECT_ROOT / "results" / "tables" / "graph_statistics.json", summary)
    return summary


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
