from __future__ import annotations

from destiny_agent.baseline.selector import select_baseline
from destiny_agent.baseline.validator import validate_baseline
from destiny_agent.grounding.answer_contract import build_structured_answer
from destiny_agent.grounding.answer_renderer import render_markdown
from destiny_agent.grounding.claim_extractor import claims_from_evidence
from destiny_agent.grounding.claim_verifier import verify_claims
from destiny_agent.grounding.context_builder import build_context_claims
from destiny_agent.models import ResearchTrace
from destiny_agent.retrieval.cache import cache_trace
from destiny_agent.retrieval.counter_evidence import run_counter_search
from destiny_agent.retrieval.query_planner import plan_queries
from destiny_agent.retrieval.recursive_retriever import retrieval_limits_for_mode, retrieve
from destiny_agent.util import stable_id, utc_now


def answer_question(question: str, mode: str = "normal") -> ResearchTrace:
    baseline_validation = validate_baseline()
    if not baseline_validation.ok:
        preview = "; ".join(baseline_validation.errors[:5])
        raise RuntimeError(f"Baseline validation failed; refusing grounded answer: {preview}")
    baseline_units = select_baseline(question, limit=8 if mode == "deep" else 5)
    trace = ResearchTrace(
        id=stable_id("trace", question, mode, utc_now()),
        user_question=question,
        mode=mode,  # type: ignore[arg-type]
        baseline_files_loaded=[str(unit.path) for unit in baseline_units],
    )
    plan = plan_queries(question, baseline_units, mode=mode)
    limits = retrieval_limits_for_mode(mode)
    retrieve(plan, trace, limits)
    if limits.get("counter_evidence_required"):
        trace.counter_evidence_queries, trace.counter_evidence_found = run_counter_search(plan["counter_evidence_queries"])
    all_evidence = trace.evidence_snippets + trace.counter_evidence_found
    runtime_claims = claims_from_evidence(trace.evidence_snippets)
    baseline_claims = build_context_claims(baseline_units, trace.evidence_snippets, question)
    all_claims = baseline_claims + runtime_claims
    verified, unsupported = verify_claims(all_claims, all_evidence)
    trace.claims = verified
    trace.unsupported_claims = unsupported
    structured = build_structured_answer(question, verified, all_evidence, unsupported)
    if structured.unsupported_claims:
        structured.short_answer = "Some candidate claims were unsupported; they are listed instead of being stated as canon."
    trace.final_answer_json = structured.to_dict()
    trace.final_answer_markdown = render_markdown(structured)
    cache_trace(trace.id, trace.to_dict())
    return trace
