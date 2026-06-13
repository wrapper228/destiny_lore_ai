from __future__ import annotations

from destiny_agent.models import DiscoveredLink
from destiny_agent.util import terms


def rank_links(links: list[DiscoveredLink], query: str, limit: int) -> tuple[list[DiscoveredLink], list[DiscoveredLink]]:
    query_terms = terms(query)
    ranked: list[DiscoveredLink] = []
    discarded: list[DiscoveredLink] = []
    for link in links:
        title_terms = terms(link.title)
        url_terms = terms(link.url.replace("/", " "))
        score = len(query_terms & title_terms) * 2 + len(query_terms & url_terms)
        lower_url = link.url.lower()
        if any(marker in lower_url for marker in ["/entries/", "/transcripts/", "/cards/"]):
            score += 3
        if any(word in lower_url for word in ["category", "template", "file"]):
            score -= 3
        link.score = float(score)
        link.reason = "ranked by query overlap and source type priority" if score > 0 else "low relevance"
        ranked.append(link)
    ranked.sort(key=lambda item: item.score, reverse=True)
    followed = [item for item in ranked if item.score > 0][:limit]
    followed_ids = {item.id for item in followed}
    for item in ranked:
        if item.id not in followed_ids:
            item.reason = item.reason or "outside link budget"
            discarded.append(item)
    return followed, discarded
