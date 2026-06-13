from __future__ import annotations

from bs4 import BeautifulSoup

from destiny_agent.models import DiscoveredLink, SearchResult, SourcePage
from destiny_agent.retrieval.cache import cache_json
from destiny_agent.retrieval.http import get_html
from destiny_agent.retrieval.link_extractor import extract_internal_links
from destiny_agent.retrieval.search_result_parser import clean_text
from destiny_agent.retrieval.source_policy import assert_runtime_url
from destiny_agent.util import stable_id, utc_now


def _page_text_and_title(html: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    for bad in soup(["script", "style", "noscript"]):
        bad.decompose()
    title = clean_text(soup.title.get_text(" ")) if soup.title else ""
    main = soup.find("main") or soup.find(id="content") or soup.body or soup
    text = clean_text(main.get_text(" "))
    return title, text


def _fetch_page(url: str, timeout: int = 20) -> str:
    response = get_html(url, timeout=timeout)
    return response.text


def open_search_result(result: SearchResult, max_links: int = 50) -> SourcePage:
    assert_runtime_url(result.url, result.source_site)
    html = _fetch_page(result.url)
    title, text = _page_text_and_title(html)
    page = SourcePage(
        id=stable_id("pg", result.id, result.url),
        url=result.url,
        title=title or result.title,
        source_site=result.source_site,
        retrieved_at=utc_now(),
        access_path="search_result" if result.access_path == "allowed_search_result" else "baseline_source_fallback",
        parent_id=result.id,
        text=text,
    )
    if result.access_path == "baseline_source_fallback":
        page.links = []
    else:
        page.links = extract_internal_links(page, html, limit=max_links)
    cache_json("pages", result.source_site, page.id, page.to_dict() | {"html": html})
    return page


def open_discovered_link(link: DiscoveredLink, max_links: int = 50) -> SourcePage:
    assert_runtime_url(link.url, link.source_site)
    html = _fetch_page(link.url)
    title, text = _page_text_and_title(html)
    page = SourcePage(
        id=stable_id("pg", link.id, link.url),
        url=link.url,
        title=title or link.title,
        source_site=link.source_site,
        retrieved_at=utc_now(),
        access_path="discovered_link",
        parent_id=link.parent_page_id,
        text=text,
    )
    page.links = extract_internal_links(page, html, limit=max_links)
    cache_json("pages", link.source_site, page.id, page.to_dict() | {"html": html})
    return page
