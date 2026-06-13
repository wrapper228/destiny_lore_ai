from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def stable_id(prefix: str, *parts: str, length: int = 12) -> str:
    raw = "|".join(parts).encode("utf-8", errors="ignore")
    return f"{prefix}_{hashlib.sha1(raw).hexdigest()[:length]}"


def slugify(value: str, limit: int = 80) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_")
    return value[:limit] or "item"


def read_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    return data


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def terms(text: str) -> set[str]:
    stop = {
        "the",
        "and",
        "or",
        "is",
        "are",
        "was",
        "were",
        "what",
        "who",
        "did",
        "does",
        "in",
        "of",
        "to",
        "a",
        "an",
        "for",
        "on",
        "with",
        "как",
        "что",
        "кто",
        "это",
        "или",
        "и",
        "в",
        "на",
    }
    normalized = "".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch))
    return {item.lower() for item in re.findall(r"[A-Za-zА-Яа-я0-9_'-]{3,}", normalized) if item.lower() not in stop}
