from __future__ import annotations

from destiny_agent.models import EvidenceSnippet
from destiny_agent.retrieval.evidence_extractor import extract_evidence
from destiny_agent.retrieval.page_reader import open_search_result
from destiny_agent.retrieval.search_destinypedia import search_destinypedia
from destiny_agent.retrieval.search_ishtar import search_ishtar


def run_counter_search(queries: list[dict], max_results: int = 3) -> tuple[list[dict], list[EvidenceSnippet]]:
    executed: list[dict] = []
    evidence: list[EvidenceSnippet] = []
    for item in queries[:2]:
        query = item["query"]
        target = item["target"]
        try:
            if target == "ishtar":
                results = search_ishtar(query, limit=max_results)
            else:
                results = search_destinypedia(query, limit=max_results)
            executed.append(item | {"result_count": len(results)})
            for result in results[:1]:
                try:
                    page = open_search_result(result, max_links=0)
                    evidence.extend(extract_evidence(page, query, max_snippets=2))
                except Exception as exc:  # noqa: BLE001
                    executed.append(item | {"counter_page_error": str(exc), "url": result.url})
        except Exception as exc:  # noqa: BLE001
            executed.append(item | {"error": str(exc)})
    return executed, evidence
