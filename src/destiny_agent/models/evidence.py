from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

from .source import SourceSite

EpistemicStatus = Literal[
    "canon_fact",
    "source_summary",
    "inference",
    "interpretation",
    "fan_theory",
    "unknown_or_unconfirmed",
]


@dataclass(slots=True)
class EvidenceSnippet:
    id: str
    source_url: str
    source_title: str
    source_site: SourceSite
    source_type: str
    retrieved_at: str
    snippet_text: str
    paraphrase: str
    entities: list[str]
    release_context: list[str]
    supports_claim_ids: list[str]
    relevance_score: float
    reliability_score: float
    epistemic_status: EpistemicStatus = "source_summary"

    def to_dict(self) -> dict:
        return asdict(self)
