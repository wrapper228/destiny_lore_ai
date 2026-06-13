from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

from .claim import AtomicClaim
from .evidence import EvidenceSnippet

ResearchMode = Literal["normal", "deep", "parallel"]


@dataclass(slots=True)
class ResearchTrace:
    id: str
    user_question: str
    mode: ResearchMode
    baseline_files_loaded: list[str] = field(default_factory=list)
    search_queries: list[dict] = field(default_factory=list)
    search_results: list[dict] = field(default_factory=list)
    pages_opened: list[dict] = field(default_factory=list)
    links_discovered: list[dict] = field(default_factory=list)
    links_followed: list[dict] = field(default_factory=list)
    links_discarded: list[dict] = field(default_factory=list)
    evidence_snippets: list[EvidenceSnippet] = field(default_factory=list)
    claims: list[AtomicClaim] = field(default_factory=list)
    counter_evidence_queries: list[dict] = field(default_factory=list)
    counter_evidence_found: list[EvidenceSnippet] = field(default_factory=list)
    unsupported_claims: list[str] = field(default_factory=list)
    final_answer_json: dict = field(default_factory=dict)
    final_answer_markdown: str = ""

    def to_dict(self) -> dict:
        data = asdict(self)
        data["evidence_snippets"] = [item.to_dict() for item in self.evidence_snippets]
        data["counter_evidence_found"] = [item.to_dict() for item in self.counter_evidence_found]
        data["claims"] = [item.to_dict() for item in self.claims]
        return data
