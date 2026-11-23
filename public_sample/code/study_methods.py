"""Selected functions from the study's common.py and build_rdf_release.py."""

from __future__ import annotations

import hashlib
from pathlib import Path
import re
from urllib.parse import quote


BASE = "https://w3id.org/copd-ct-evidence/resource/"


def iri(kind: str, identifier: str) -> str:
    safe = quote(str(identifier), safe="")
    return f"<{BASE}{kind}/{safe}>"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normalize_doi(value: str | None) -> str:
    if not value:
        return ""
    doi = value.strip().lower()
    if doi in {"nan", "none", "null", "n/a", "na"}:
        return ""
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    doi = re.sub(r"^doi:\s*", "", doi)
    return doi.strip().rstrip(".")
