from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

SourceSite = Literal["ishtar", "destinypedia", "bungie_official"]
AccessPath = Literal["search_result", "discovered_link", "baseline_release_source", "baseline_source_fallback"]


@dataclass(slots=True)
class SearchResult:
    id: str
    query: str
    url: str
    title: str
    source_site: SourceSite
    snippet: str = ""
    rank: int = 0
    score: float = 0.0
    reason: str = ""
    access_path: str = "allowed_search_result"

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class DiscoveredLink:
    id: str
    parent_page_id: str
    url: str
    title: str
    source_site: SourceSite
    score: float = 0.0
    reason: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class SourcePage:
    id: str
    url: str
    title: str
    source_site: SourceSite
    retrieved_at: str
    access_path: AccessPath
    parent_id: str | None = None
    text: str = ""
    links: list[DiscoveredLink] = field(default_factory=list)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["links"] = [link.to_dict() for link in self.links]
        return data
