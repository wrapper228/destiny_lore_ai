from __future__ import annotations

from pathlib import Path

from destiny_agent.paths import cache_root
from destiny_agent.util import slugify, write_json


def cache_json(kind: str, source_site: str, key: str, data: dict) -> Path:
    path = cache_root() / kind / source_site / f"{slugify(key)}.json"
    write_json(path, data)
    return path


def cache_trace(trace_id: str, data: dict) -> Path:
    path = cache_root() / "traces" / f"{slugify(trace_id)}.json"
    write_json(path, data)
    return path
