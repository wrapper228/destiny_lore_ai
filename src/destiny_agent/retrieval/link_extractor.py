from __future__ import annotations

from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from destiny_agent.models import DiscoveredLink, SourcePage
from destiny_agent.retrieval.search_result_parser import clean_text
from destiny_agent.retrieval.source_policy import assert_runtime_url
from destiny_agent.util import stable_id


def extract_internal_links(page: SourcePage, html: str, limit: int = 50) -> list[DiscoveredLink]:
    soup = BeautifulSoup(html, "html.parser")
    links: list[DiscoveredLink] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        title = clean_text(anchor.get_text(" "))
        if not title or len(title) < 3:
            continue
        url = urljoin(page.url, str(anchor["href"])).split("#", 1)[0]
        if url in seen:
            continue
        try:
            assert_runtime_url(url, page.source_site)
        except ValueError:
            continue
        parsed = urlparse(url)
        lower = parsed.path.lower()
        if any(skip in lower for skip in ["/user", "special:", "category:", "file:", "help:"]):
            continue
        seen.add(url)
        links.append(
            DiscoveredLink(
                id=stable_id("ln", page.id, url),
                parent_page_id=page.id,
                url=url,
                title=title,
                source_site=page.source_site,
                reason="internal link extracted from allowed page",
            )
        )
        if len(links) >= limit:
            break
    return links
