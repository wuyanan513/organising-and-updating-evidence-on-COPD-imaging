from __future__ import annotations

import hashlib
import json
import logging
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def run_id(prefix: str) -> str:
    return f"{prefix}_{utc_now().strftime('%Y%m%dT%H%M%SZ')}"


def ensure_project_dirs() -> None:
    directories = [
        "data/raw/pubmed",
        "data/raw/openalex",
        "data/raw/crossref",
        "data/interim",
        "data/processed",
        "annotations",
        "graph/nodes",
        "graph/relationships",
        "graph/releases",
        "experiments/retrieval",
        "experiments/extraction",
        "experiments/updates",
        "experiments/qa",
        "experiments/topic_discovery",
        "results/tables",
        "results/figures",
        "manuscript",
        "logs",
    ]
    for directory in directories:
        (PROJECT_ROOT / directory).mkdir(parents=True, exist_ok=True)


def configure_logging(name: str) -> logging.Logger:
    ensure_project_dirs()
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    if logger.handlers:
        return logger
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    file_handler = logging.FileHandler(
        PROJECT_ROOT / "logs" / f"{name}_{utc_now().strftime('%Y%m%d')}.log",
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )


def append_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")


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


def normalize_title(value: str | None) -> str:
    if not value:
        return ""
    title = value.lower()
    title = re.sub(r"<[^>]+>", " ", title)
    title = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", title)
    return re.sub(r"\s+", " ", title).strip()


def environment_metadata() -> dict[str, Any]:
    return {
        "python": os.sys.version,
        "platform": os.name,
        "project_root": str(PROJECT_ROOT),
        "timestamp_utc": utc_now().isoformat(),
    }
