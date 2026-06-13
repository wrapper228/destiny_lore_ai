from __future__ import annotations

from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def baseline_root() -> Path:
    return repo_root() / "baseline_lore"


def cache_root() -> Path:
    return repo_root() / "cache"


def config_root() -> Path:
    return repo_root() / "configs"
