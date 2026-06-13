from __future__ import annotations

from destiny_agent.models import BaselineUnit


def render_baseline_markdown(unit: BaselineUnit) -> str:
    lines = [
        f"# {unit.title}",
        "",
        "## Status",
        f"- Coverage: {unit.raw.get('coverage_level', 'unknown')}",
        f"- Verification status: {unit.raw.get('status', 'draft')}",
        "",
        "## Source Claims",
    ]
    for claim in unit.claims:
        lines.append(f"- [claim: {claim.get('id')}] {claim.get('text')}")
    if unit.raw.get("known_ambiguities"):
        lines.extend(["", "## Ambiguities and Careful Phrasing"])
        for item in unit.raw["known_ambiguities"]:
            lines.append(f"- {item}")
    if unit.search_seeds:
        lines.extend(["", "## Search Seeds"])
        for target, seeds in unit.search_seeds.items():
            lines.append(f"- {target}: {', '.join(seeds)}")
    return "\n".join(lines) + "\n"
