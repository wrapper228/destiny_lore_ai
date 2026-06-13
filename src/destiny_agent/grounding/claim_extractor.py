from __future__ import annotations

from destiny_agent.models import AtomicClaim, EvidenceSnippet


def claims_from_evidence(evidence: list[EvidenceSnippet]) -> list[AtomicClaim]:
    claims: list[AtomicClaim] = []
    for index, item in enumerate(evidence, start=1):
        text = item.paraphrase
        if len(text) > 320:
            text = text[:317].rstrip() + "..."
        claim = AtomicClaim(
            id=f"runtime_claim_{index:03d}",
            text=f"Retrieved source summary: {text}",
            status=item.epistemic_status,
            confidence="medium" if item.source_site == "destinypedia" else "high",
            evidence_ids=[item.id],
            source_urls=[item.source_url],
            notes="Runtime claim extracted directly from retrieved snippet.",
            forbidden_overstatements=[],
        )
        item.supports_claim_ids.append(claim.id)
        claims.append(claim)
    return claims
