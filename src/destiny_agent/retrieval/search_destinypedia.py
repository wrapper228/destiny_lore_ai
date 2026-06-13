from __future__ import annotations

from urllib.parse import quote

from destiny_agent.models import SearchResult
from destiny_agent.retrieval.cache import cache_json
from destiny_agent.retrieval.destinypedia_fallback import fallback_destinypedia_results
from destiny_agent.retrieval.http import get_html
from destiny_agent.retrieval.search_result_parser import parse_search_results

BASE_URL = "https://www.destinypedia.com/index.php?search={query}"


def search_destinypedia(query: str, limit: int = 10, timeout: int = 20) -> list[SearchResult]:
    url = BASE_URL.format(query=quote(query))
    try:
        response = get_html(url, timeout=timeout)
    except Exception as exc:  # noqa: BLE001
        fallback = fallback_destinypedia_results(query, limit=limit)
        cache_json(
            "search_results",
            "destinypedia",
            query,
            {"query": query, "url": url, "error": str(exc), "fallback_results": [item.to_dict() for item in fallback]},
        )
        if fallback:
            return fallback
        raise
    cache_json("search_results", "destinypedia", query, {"query": query, "url": url, "html": response.text})
    return parse_search_results(query, "destinypedia", url, response.text, limit=limit)
