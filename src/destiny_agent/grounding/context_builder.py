from __future__ import annotations

from destiny_agent.baseline.claim_loader import claims_from_baseline
from destiny_agent.models import AtomicClaim, BaselineUnit, EvidenceSnippet
from destiny_agent.util import terms


def build_context_claims(baseline_units: list[BaselineUnit], evidence: list[EvidenceSnippet], question: str = "") -> list[AtomicClaim]:
    claims: list[AtomicClaim] = []
    query_terms = terms(question)
    for unit in baseline_units:
        unit_claims = claims_from_baseline(unit)
        unit_terms = terms(unit.title)
        whole_unit_threshold = min(2, len(unit_terms)) if unit_terms else 1
        include_whole_unit = (
            len(query_terms & unit_terms) >= whole_unit_threshold
            and unit.raw.get("type") != "timeline_baseline"
        )
        claim_threshold = 2 if len(query_terms) >= 2 else 1
        for claim in unit_claims:
            if include_whole_unit or not query_terms or len(query_terms & terms(claim.text)) >= claim_threshold:
                claims.append(claim)
    return claims
