from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class BaselineUnit:
    path: Path
    raw: dict
    score: float = 0.0

    @property
    def id(self) -> str:
        return str(self.raw.get("id", self.path.stem))

    @property
    def title(self) -> str:
        return str(self.raw.get("title", self.id))

    @property
    def claims(self) -> list[dict]:
        return list(self.raw.get("claims") or [])

    @property
    def search_seeds(self) -> dict:
        return dict(self.raw.get("search_seeds") or {})

    @property
    def related_entities(self) -> list[str]:
        return list(self.raw.get("related_entities") or [])


@dataclass(slots=True)
class BaselineValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def extend(self, other: "BaselineValidationResult") -> None:
        self.errors.extend(other.errors)
        self.warnings.extend(other.warnings)
        self.ok = self.ok and other.ok
