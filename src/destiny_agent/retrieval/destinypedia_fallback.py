from __future__ import annotations

from destiny_agent.baseline.loader import load_answerable_baseline
from destiny_agent.models import SearchResult
from destiny_agent.util import stable_id, terms


def fallback_destinypedia_results(query: str, limit: int = 10) -> list[SearchResult]:
    """Return only source-checked Destinypedia URLs already present in baseline evidence."""
    query_terms = terms(query)
    results: list[SearchResult] = []
    seen: set[str] = set()
    for unit in load_answerable_baseline():
        unit_text = " ".join(
            [unit.id, unit.title, *unit.related_entities]
            + [str(claim.get("text", "")) for claim in unit.claims]
        )
        unit_score = len(query_terms & terms(unit_text))
        if unit_score <= 0:
            continue
        for claim in unit.claims:
            claim_score = len(query_terms & terms(str(claim.get("text", ""))))
            for evidence in claim.get("evidence", []):
                if evidence.get("source_site") != "destinypedia":
                    continue
                evidence_text = " ".join(
                    [
                        str(evidence.get("source_title", "")),
                        str(evidence.get("source_url", "")),
                    ]
                )
                evidence_score = len(query_terms & terms(evidence_text))
                if claim_score <= 0 and evidence_score <= 0:
                    continue
                url = str(evidence.get("source_url", ""))
                if not url or url in seen:
                    continue
                seen.add(url)
                results.append(
                    SearchResult(
                        id=stable_id("sr", "destinypedia_fallback", query, url),
                        query=query,
                        url=url,
                        title=str(evidence.get("source_title") or url),
                        source_site="destinypedia",
                        snippet=str(claim.get("text", "")),
                        rank=len(results) + 1,
                        score=float(unit_score + claim_score + evidence_score),
                        reason="source-checked baseline fallback after Destinypedia search endpoint failed",
                        access_path="baseline_source_fallback",
                    )
                )
    return sorted(results, key=lambda item: item.score, reverse=True)[:limit]
