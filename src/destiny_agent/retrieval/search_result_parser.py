from __future__ import annotations

import re
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from destiny_agent.models import SearchResult
from destiny_agent.retrieval.source_policy import assert_runtime_url
from destiny_agent.util import stable_id, terms


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def parse_search_results(query: str, source_site: str, search_url: str, html: str, limit: int = 10) -> list[SearchResult]:
    assert_runtime_url(search_url, source_site)
    soup = BeautifulSoup(html, "html.parser")
    query_terms = terms(query)
    results: list[SearchResult] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        href = str(anchor.get("href"))
        url = urljoin(search_url, href)
        if url in seen:
            continue
        parsed = urlparse(url)
        if parsed.fragment:
            url = url.split("#", 1)[0]
        try:
            assert_runtime_url(url, source_site)
        except ValueError:
            continue
        title = clean_text(anchor.get_text(" "))
        if not title or title.lower() in {"edit", "view source", "history", "next", "previous"}:
            continue
        path = parsed.path.lower()
        if any(skip in path for skip in ["/user", "/special:", "/category:", "/file:", "/help:", "/index.php?title=special"]):
            continue
        score = len(query_terms & terms(title))
        if source_site == "ishtar" and any(marker in path for marker in ["/entries/", "/transcripts/", "/cards/"]):
            score += 3
        if source_site == "destinypedia" and "/wiki/" not in path:
            score += 1
        if score <= 0:
            continue
        seen.add(url)
        results.append(
            SearchResult(
                id=stable_id("sr", source_site, query, url),
                query=query,
                url=url,
                title=title,
                source_site=source_site,  # type: ignore[arg-type]
                snippet="",
                rank=len(results) + 1,
                score=float(score),
                reason="parsed from allowed search page",
            )
        )
    return sorted(results, key=lambda item: item.score, reverse=True)[:limit]
