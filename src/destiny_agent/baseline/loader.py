from __future__ import annotations

from pathlib import Path

from destiny_agent.models import BaselineUnit
from destiny_agent.paths import baseline_root
from destiny_agent.util import read_yaml


def iter_claim_files(root: Path | None = None) -> list[Path]:
    base = root or baseline_root()
    return sorted(base.rglob("*.claims.yaml"))


def load_baseline_unit(path: Path) -> BaselineUnit:
    return BaselineUnit(path=path, raw=read_yaml(path))


def load_all_baseline(root: Path | None = None) -> list[BaselineUnit]:
    return [load_baseline_unit(path) for path in iter_claim_files(root)]


def load_answerable_baseline(root: Path | None = None) -> list[BaselineUnit]:
    allowed_statuses = {"source_checked", "validator_passed", "human_verified"}
    return [unit for unit in load_all_baseline(root) if unit.raw.get("status") in allowed_statuses]
