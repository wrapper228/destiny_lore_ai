from __future__ import annotations

from destiny_agent.models import ResearchTrace
from destiny_agent.paths import config_root
from destiny_agent.retrieval.evidence_extractor import extract_evidence
from destiny_agent.retrieval.link_ranker import rank_links
from destiny_agent.retrieval.page_reader import open_discovered_link, open_search_result
from destiny_agent.retrieval.search_destinypedia import search_destinypedia
from destiny_agent.retrieval.search_ishtar import search_ishtar
from destiny_agent.util import read_yaml


def retrieve(plan: dict, trace: ResearchTrace, limits: dict) -> None:
    max_queries = int(limits["max_search_queries"])
    max_pages = int(limits["max_pages_opened"])
    max_links_per_page = int(limits["max_links_per_page"])
    pages_opened = 0
    for query_item in plan["main_queries"][:max_queries]:
        query = query_item["query"]
        target = query_item["target"]
        trace.search_queries.append(query_item)
        try:
            results = search_ishtar(query, limit=5) if target == "ishtar" else search_destinypedia(query, limit=5)
        except Exception as exc:  # noqa: BLE001
            trace.search_results.append(query_item | {"error": str(exc)})
            continue
        trace.search_results.extend([item.to_dict() for item in results])
        for result in results[:2]:
            if pages_opened >= max_pages:
                return
            try:
                page = open_search_result(result)
            except Exception as exc:  # noqa: BLE001
                trace.pages_opened.append(result.to_dict() | {"error": str(exc)})
                continue
            pages_opened += 1
            trace.pages_opened.append(page.to_dict())
            trace.links_discovered.extend([link.to_dict() for link in page.links])
            trace.evidence_snippets.extend(extract_evidence(page, query))
            if result.access_path != "allowed_search_result":
                continue
            if int(limits.get("max_depth", 1)) < 1:
                continue
            followed, discarded = rank_links(page.links, query, limit=max_links_per_page)
            trace.links_discarded.extend([link.to_dict() for link in discarded])
            for link in followed[:max_links_per_page]:
                if pages_opened >= max_pages:
                    return
                try:
                    child = open_discovered_link(link)
                except Exception as exc:  # noqa: BLE001
                    trace.links_followed.append(link.to_dict() | {"error": str(exc)})
                    continue
                pages_opened += 1
                trace.links_followed.append(link.to_dict())
                trace.pages_opened.append(child.to_dict())
                trace.evidence_snippets.extend(extract_evidence(child, query))


def retrieval_limits_for_mode(mode: str) -> dict:
    config = read_yaml(config_root() / "retrieval.yaml")
    return config[mode]
