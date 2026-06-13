from __future__ import annotations

from urllib.parse import quote

from destiny_agent.models import SearchResult
from destiny_agent.retrieval.cache import cache_json
from destiny_agent.retrieval.http import get_html
from destiny_agent.retrieval.search_result_parser import parse_search_results

BASE_URL = "https://www.ishtar-collective.net/search/{query}"


def search_ishtar(query: str, limit: int = 10, timeout: int = 20) -> list[SearchResult]:
    url = BASE_URL.format(query=quote(query))
    response = get_html(url, timeout=timeout)
    cache_json("search_results", "ishtar", query, {"query": query, "url": url, "html": response.text})
    return parse_search_results(query, "ishtar", url, response.text, limit=limit)
