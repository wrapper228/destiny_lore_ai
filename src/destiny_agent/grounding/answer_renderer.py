from __future__ import annotations

from destiny_agent.models import StructuredAnswer


def render_markdown(answer: StructuredAnswer) -> str:
    lines = ["## Short Answer", answer.short_answer, ""]
    if answer.what_is_confirmed:
        lines.append("## What Is Confirmed")
        for item in answer.what_is_confirmed[:8]:
            ev = ", ".join(item.get("supporting_evidence_ids", []))
            lines.append(f"- {item['claim']} ({ev})")
        lines.append("")
    if answer.what_is_not_confirmed:
        lines.append("## What Is Not Confirmed / Commonly Overstated")
        for item in answer.what_is_not_confirmed:
            lines.append(f"- {item['claim']}: {item['reason']}")
        lines.append("")
    if answer.interpretation:
        lines.append("## Interpretation / Uncertainty")
        for item in answer.interpretation:
            lines.append(f"- {item['text']}")
        lines.append("")
    if answer.open_questions:
        lines.append("## Open Questions")
        for item in answer.open_questions:
            lines.append(f"- {item}")
        lines.append("")
    if answer.sources:
        lines.append("## Sources")
        for source in answer.sources[:12]:
            lines.append(f"- [{source['title']}]({source['url']}) - {source['source_site']} / {source['source_type']} / {source['id']}")
    return "\n".join(lines).strip() + "\n"
