from __future__ import annotations

from destiny_agent.baseline.validator import validate_baseline
from destiny_agent.research.normal_research import answer_question


def destiny_answer_grounded(question: str, mode: str = "normal") -> dict:
    trace = answer_question(question, mode=mode)
    return trace.to_dict()


def destiny_validate_baseline() -> dict:
    result = validate_baseline()
    return {"ok": result.ok, "errors": result.errors, "warnings": result.warnings}
