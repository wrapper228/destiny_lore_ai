from __future__ import annotations

from destiny_agent.models import AtomicClaim, EvidenceSnippet, StructuredAnswer, StructuredClaim


def build_structured_answer(question: str, claims: list[AtomicClaim], evidence: list[EvidenceSnippet], unsupported: list[str]) -> StructuredAnswer:
    sources = []
    seen_sources: set[str] = set()
    for item in evidence:
        if item.id in seen_sources:
            continue
        seen_sources.add(item.id)
        sources.append(
            {
                "id": item.id,
                "title": item.source_title,
                "url": item.source_url,
                "source_site": item.source_site,
                "source_type": item.source_type,
            }
        )
    for claim in claims:
        if claim.evidence_ids:
            continue
        for index, url in enumerate(claim.source_urls, start=1):
            if url in seen_sources:
                continue
            seen_sources.add(url)
            sources.append(
                {
                    "id": f"{claim.id}_src_{index}",
                    "title": url,
                    "url": url,
                    "source_site": "baseline",
                    "source_type": "baseline_claim_source",
                }
            )
    structured_claims = [
        StructuredClaim(
            claim=claim.text,
            status=claim.status,
            confidence=claim.confidence,
            supporting_evidence_ids=claim.evidence_ids,
        )
        for claim in claims
    ]
    confirmed = [
        {"claim": claim.text, "supporting_evidence_ids": claim.evidence_ids or claim.source_urls}
        for claim in claims
        if claim.status in {"canon_fact", "source_summary"}
    ]
    not_confirmed = [{"claim": item, "reason": "No retrieved source directly supports this claim."} for item in unsupported]
    seen_cautions = {item["claim"] for item in not_confirmed}
    for claim in claims:
        for forbidden in claim.forbidden_overstatements:
            if forbidden in seen_cautions:
                continue
            seen_cautions.add(forbidden)
            not_confirmed.append(
                {
                    "claim": forbidden,
                    "reason": claim.notes or "Baseline policy flags this as an overstatement unless current retrieved evidence directly supports it.",
                }
            )
    if evidence:
        short = "I found live source-backed evidence and rendered only supported or explicitly scoped claims."
    elif claims:
        short = "Live retrieval did not produce enough snippets, so this answer is limited to source-backed baseline orientation."
    else:
        short = "I could not retrieve enough evidence to answer this as a grounded lore claim."
    return StructuredAnswer(
        short_answer=short,
        claims=structured_claims,
        what_is_confirmed=confirmed,
        what_is_not_confirmed=not_confirmed,
        interpretation=[],
        sources=sources,
        unsupported_claims=unsupported,
        open_questions=[] if evidence or claims else [f"Live retrieval did not find enough evidence for: {question}"],
    )
