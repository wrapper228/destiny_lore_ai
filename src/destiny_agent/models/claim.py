from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

from .evidence import EpistemicStatus

Confidence = Literal["high", "medium", "low"]


@dataclass(slots=True)
class AtomicClaim:
    id: str
    text: str
    status: EpistemicStatus
    confidence: Confidence
    evidence_ids: list[str]
    source_urls: list[str]
    notes: str | None = None
    forbidden_overstatements: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)
