from destiny_agent.baseline.selector import select_baseline
from destiny_agent.baseline.validator import validate_baseline
from destiny_agent.models import BaselineUnit
from destiny_agent.baseline.claim_loader import claims_from_baseline
from destiny_agent.grounding.answer_contract import build_structured_answer
from destiny_agent.grounding.context_builder import build_context_claims
from destiny_agent.retrieval.query_planner import plan_queries
from destiny_agent.retrieval.destinypedia_fallback import fallback_destinypedia_results
from destiny_agent.retrieval.search_destinypedia import search_destinypedia
from destiny_agent.util import terms


def test_baseline_validates():
    result = validate_baseline()
    assert result.ok, result.errors


def test_monument_query_does_not_pull_moments_2024_claims():
    units = select_baseline("What is Monument of Triumph?", limit=8)
    claims = build_context_claims(units, [], "What is Monument of Triumph?")
    texts = [claim.text for claim in claims]
    assert any("Monument of Triumph" in text and "June 9, 2026" in text for text in texts)
    assert not any("Moments of Triumph 2024 returned" in text for text in texts)


def test_forbidden_overstatement_is_rendered_as_not_confirmed():
    units = select_baseline("Did Savathun steal the Light?", limit=8)
    claims = build_context_claims(units, [], "Did Savathun steal the Light?")
    answer = build_structured_answer("Did Savathun steal the Light?", claims, [], [])
    cautions = [item["claim"] for item in answer.what_is_not_confirmed]
    assert "Savathun stole the Light." in cautions


def test_query_planner_filters_unrelated_timeline_seeds():
    units = select_baseline("What is Monument of Triumph?", limit=8)
    plan = plan_queries("What is Monument of Triumph?", units, mode="normal")
    queries = [item["query"] for item in plan["main_queries"]]
    assert "Monument of Triumph" in queries
    assert "Oryx Taken King Books of Sorrow" not in queries


def test_query_planner_preserves_seed_targets():
    units = select_baseline("When did Renegades launch?", limit=8)
    plan = plan_queries("When did Renegades launch?", units, mode="normal")
    by_query = {item["query"]: item["target"] for item in plan["main_queries"]}
    assert by_query.get("Renegades") != "ishtar"


def test_draft_baseline_claims_are_not_answerable(tmp_path):
    unit = BaselineUnit(
        path=tmp_path / "draft.claims.yaml",
        raw={
            "id": "draft",
            "title": "Draft",
            "status": "draft",
            "claims": [
                {
                    "id": "draft_001",
                    "text": "Draft claim with a URL must not become answerable.",
                    "status": "source_summary",
                    "confidence": "high",
                    "evidence": [
                        {
                            "source_url": "https://www.destinypedia.com/Draft",
                            "source_title": "Draft",
                            "source_site": "destinypedia",
                            "source_type": "wiki_page",
                        }
                    ],
                }
            ],
        },
    )
    assert claims_from_baseline(unit) == []


def test_destinypedia_search_has_source_checked_fallback():
    results = search_destinypedia("Savathun", limit=3)
    assert results
    assert all(result.source_site == "destinypedia" for result in results)


def test_destinypedia_fallback_filters_unrelated_unit_claims():
    results = fallback_destinypedia_results("Monument of Triumph", limit=10)
    urls = {result.url for result in results}
    assert "https://www.destinypedia.com/The_Taken_King" not in urls
    assert "https://www.destinypedia.com/The_Final_Shape" not in urls


def test_terms_normalize_destiny_diacritics():
    assert "savathun" in terms("Savathûn, the Witch Queen")
