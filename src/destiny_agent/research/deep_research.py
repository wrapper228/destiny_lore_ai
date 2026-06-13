from __future__ import annotations

from destiny_agent.research.normal_research import answer_question


def deep_research(question: str):
    return answer_question(question, mode="deep")
