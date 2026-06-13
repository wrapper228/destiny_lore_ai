from __future__ import annotations

import re

from destiny_agent.models import EvidenceSnippet, SourcePage
from destiny_agent.util import stable_id, terms


def _source_type(page: SourcePage) -> str:
    url = page.url.lower()
    if page.source_site == "ishtar":
        if "/transcripts/" in url or "/interactions/" in url:
            return "transcript"
        if "/entries/" in url:
            return "lore_entry"
        if "/cards/" in url:
            return "grimoire"
        if "/records/" in url:
            return "record"
        if "/items/" in url:
            return "item_lore"
    if page.source_site == "destinypedia":
        return "wiki_page"
    return "unknown"


def _reliability(page: SourcePage, source_type: str) -> float:
    table = {
        "transcript": 0.95,
        "interaction": 0.95,
        "lore_entry": 0.9,
        "grimoire": 0.85,
        "record": 0.75,
        "item_lore": 0.7,
        "wiki_page": 0.5,
    }
    return table.get(source_type, 0.4)


def extract_evidence(page: SourcePage, query: str, max_snippets: int = 4) -> list[EvidenceSnippet]:
    query_terms = terms(query)
    threshold = 2 if len(query_terms) >= 2 else 1
    sentences = [item.strip() for item in re.split(r"(?<=[.!?])\s+", page.text) if len(item.strip()) > 60]
    candidates: list[tuple[float, str]] = []
    for sentence in sentences:
        overlap = query_terms & terms(sentence)
        score = float(len(overlap))
        if score >= threshold:
            candidates.append((score, sentence[:700]))
    candidates.sort(key=lambda item: item[0], reverse=True)
    source_type = _source_type(page)
    evidence: list[EvidenceSnippet] = []
    for index, (score, snippet) in enumerate(candidates[:max_snippets], start=1):
        evidence.append(
            EvidenceSnippet(
                id=stable_id("ev", page.id, query, str(index)),
                source_url=page.url,
                source_title=page.title,
                source_site=page.source_site,
                source_type=source_type,
                retrieved_at=page.retrieved_at,
                snippet_text=snippet,
                paraphrase=snippet,
                entities=sorted(query_terms & terms(snippet)),
                release_context=[],
                supports_claim_ids=[],
                relevance_score=score,
                reliability_score=_reliability(page, source_type),
                epistemic_status="source_summary",
            )
        )
    return evidence
