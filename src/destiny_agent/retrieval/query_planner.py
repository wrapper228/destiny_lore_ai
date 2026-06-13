from __future__ import annotations

from destiny_agent.models import BaselineUnit
from destiny_agent.util import terms


def plan_queries(question: str, baseline_units: list[BaselineUnit], mode: str = "normal") -> dict:
    seeds: list[dict] = []
    seen_seeds: set[tuple[str, str]] = set()
    query_terms = terms(question)
    for unit in baseline_units:
        for target in ("ishtar", "destinypedia"):
            for seed in unit.search_seeds.get(target, []):
                seed_terms = terms(seed)
                threshold = 2 if len(query_terms) >= 2 and len(seed_terms) >= 2 else 1
                if len(query_terms & seed_terms) < threshold:
                    continue
                key = (target, seed)
                if key not in seen_seeds:
                    seen_seeds.add(key)
                    seeds.append({"query": seed, "target": target})
    main_limit = 2 if mode == "normal" else 6
    main_queries = [
        {"query": question, "target": "ishtar", "reason": "primary evidence"},
        {"query": question, "target": "destinypedia", "reason": "overview and link discovery"},
    ]
    for seed in seeds[:main_limit]:
        main_queries.append(seed | {"reason": "baseline search seed"})
    counter = [
        {"query": f"{question} not confirmed", "target": "ishtar", "reason": "check for overstatement"},
        {"query": f"{question} contradiction", "target": "destinypedia", "reason": "check for ambiguity"},
    ]
    return {
        "main_queries": main_queries,
        "alias_queries": [],
        "counter_evidence_queries": counter,
        "expected_source_types": ["transcript", "lore_entry", "grimoire", "wiki_page"],
    }
