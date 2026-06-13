from __future__ import annotations

from destiny_agent.models import AtomicClaim, BaselineUnit


def claims_from_baseline(unit: BaselineUnit) -> list[AtomicClaim]:
    if unit.raw.get("status") not in {"source_checked", "validator_passed", "human_verified"}:
        return []
    loaded: list[AtomicClaim] = []
    for raw in unit.claims:
        evidence_urls = [
            str(item.get("source_url"))
            for item in raw.get("evidence", [])
            if item.get("source_url")
        ]
        loaded.append(
            AtomicClaim(
                id=str(raw["id"]),
                text=str(raw["text"]),
                status=str(raw.get("status", "source_summary")),  # type: ignore[arg-type]
                confidence=str(raw.get("confidence", "medium")),  # type: ignore[arg-type]
                evidence_ids=[],
                source_urls=evidence_urls,
                notes=raw.get("notes"),
                forbidden_overstatements=list(raw.get("forbidden_overstatements") or []),
            )
        )
    return loaded
