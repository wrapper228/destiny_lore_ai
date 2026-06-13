from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(slots=True)
class StructuredClaim:
    claim: str
    status: str
    confidence: str
    supporting_evidence_ids: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class StructuredAnswer:
    short_answer: str
    claims: list[StructuredClaim]
    what_is_confirmed: list[dict]
    what_is_not_confirmed: list[dict]
    interpretation: list[dict]
    sources: list[dict]
    unsupported_claims: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["claims"] = [claim.to_dict() for claim in self.claims]
        return data
