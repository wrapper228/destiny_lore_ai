from __future__ import annotations

from destiny_agent.baseline.loader import load_answerable_baseline
from destiny_agent.models import BaselineUnit
from destiny_agent.util import terms


def _unit_text(unit: BaselineUnit) -> str:
    chunks = [unit.id, unit.title]
    chunks.extend(unit.related_entities)
    for group in unit.search_seeds.values():
        if isinstance(group, list):
            chunks.extend(str(item) for item in group)
    for claim in unit.claims:
        chunks.append(str(claim.get("text", "")))
    return " ".join(chunks)


def select_baseline(question: str, limit: int = 5) -> list[BaselineUnit]:
    query_terms = terms(question)
    selected: list[BaselineUnit] = []
    for unit in load_answerable_baseline():
        unit_terms = terms(_unit_text(unit))
        overlap = query_terms & unit_terms
        score = len(overlap)
        if question.lower() in unit.title.lower():
            score += 5
        if score:
            unit.score = float(score)
            selected.append(unit)
    return sorted(selected, key=lambda item: item.score, reverse=True)[:limit]
