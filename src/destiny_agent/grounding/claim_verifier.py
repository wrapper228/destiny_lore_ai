from __future__ import annotations

from destiny_agent.models import AtomicClaim, EvidenceSnippet


def verify_claims(claims: list[AtomicClaim], evidence: list[EvidenceSnippet]) -> tuple[list[AtomicClaim], list[str]]:
    evidence_ids = {item.id for item in evidence}
    verified: list[AtomicClaim] = []
    unsupported: list[str] = []
    for claim in claims:
        if claim.status == "unknown_or_unconfirmed":
            verified.append(claim)
            continue
        if not claim.evidence_ids and not claim.source_urls:
            unsupported.append(claim.text)
            continue
        if claim.evidence_ids and not any(item in evidence_ids for item in claim.evidence_ids):
            unsupported.append(claim.text)
            continue
        verified.append(claim)
    return verified, unsupported
