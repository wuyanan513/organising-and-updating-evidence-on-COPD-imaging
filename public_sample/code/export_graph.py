"""Export the article–finding–passage links in the public findings sample.

The resource namespace and percent-encoding follow the study pipeline's
build_rdf_release.py. The graph excerpt uses the N-Triples subset of Turtle.
"""

import argparse
import csv
from pathlib import Path
import sys
from study_methods import iri


VOCAB = "https://w3id.org/copd-ct-evidence/"
RDF_TYPE = "<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>"
SAMPLE = Path(__file__).resolve().parents[1] / "data" / "findings.csv"


def graph_text(path):
    required = {"article_id", "finding_id", "evidence_span_id"}
    statements = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if not required.issubset(rows.fieldnames or []):
            raise ValueError("Missing a required identifier column")
        for row in rows:
            if any(not row[field] for field in required):
                raise ValueError(f"Empty identifier at CSV line {rows.line_num}")
            article = iri("article", row["article_id"])
            finding = iri("finding", row["finding_id"])
            span = iri("evidence-span", row["evidence_span_id"])
            statements.update([
                (article, RDF_TYPE, f"<{VOCAB}Article>"),
                (finding, RDF_TYPE, f"<{VOCAB}Finding>"),
                (span, RDF_TYPE, f"<{VOCAB}EvidenceSpan>"),
                (article, f"<{VOCAB}reports>", finding),
                (finding, f"<{VOCAB}supportedBy>", span),
            ])
    return "".join(f"{s} {p} {o} .\n" for s, p, o in sorted(statements))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("findings", type=Path, nargs="?", default=SAMPLE)
    parser.add_argument("--output", type=Path, help="Write to a file. The default is stdout.")
    args = parser.parse_args()
    content = graph_text(args.findings).encode("utf-8")
    if args.output:
        args.output.write_bytes(content)
    else:
        sys.stdout.buffer.write(content)


if __name__ == "__main__":
    main()
