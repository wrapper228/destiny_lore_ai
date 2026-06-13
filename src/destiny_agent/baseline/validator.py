from __future__ import annotations

from pathlib import Path

from destiny_agent.baseline.citation_checker import missing_evidence_fields, source_domain_error
from destiny_agent.baseline.loader import iter_claim_files, load_baseline_unit
from destiny_agent.models import BaselineValidationResult
from destiny_agent.paths import baseline_root

ALLOWED_FILE_STATUSES = {"draft", "source_checked", "validator_passed", "human_verified"}
ALLOWED_CLAIM_STATUSES = {
    "canon_fact",
    "source_summary",
    "inference",
    "interpretation",
    "fan_theory",
    "unknown_or_unconfirmed",
}
ALLOWED_CONFIDENCE = {"high", "medium", "low"}


def validate_claims_file(path: Path) -> BaselineValidationResult:
    result = BaselineValidationResult(ok=True)
    unit = load_baseline_unit(path)
    raw = unit.raw
    for field in ("id", "title", "type", "coverage_level", "status"):
        if not raw.get(field):
            result.errors.append(f"{path}: missing metadata field {field}")
    if raw.get("status") not in ALLOWED_FILE_STATUSES:
        result.errors.append(f"{path}: invalid file status {raw.get('status')!r}")
    if raw.get("status") == "human_verified":
        result.warnings.append(f"{path}: human_verified must only be set manually by a human reviewer")
    claims = raw.get("claims")
    if not isinstance(claims, list) or not claims:
        result.errors.append(f"{path}: claims must be a non-empty list")
        result.ok = False
        return result
    for claim in claims:
        claim_id = claim.get("id", "<missing id>")
        for field in ("id", "text", "status", "confidence"):
            if not claim.get(field):
                result.errors.append(f"{path}: claim {claim_id} missing {field}")
        if claim.get("status") not in ALLOWED_CLAIM_STATUSES:
            result.errors.append(f"{path}: claim {claim_id} invalid status {claim.get('status')!r}")
        if claim.get("confidence") not in ALLOWED_CONFIDENCE:
            result.errors.append(f"{path}: claim {claim_id} invalid confidence {claim.get('confidence')!r}")
        evidence = claim.get("evidence") or []
        if claim.get("status") != "unknown_or_unconfirmed" and not evidence:
            result.errors.append(f"{path}: claim {claim_id} needs at least one evidence item")
        for item in evidence:
            missing = missing_evidence_fields(item)
            if missing:
                result.errors.append(f"{path}: claim {claim_id} evidence missing {', '.join(missing)}")
            domain_error = source_domain_error(item)
            if domain_error:
                result.errors.append(f"{path}: claim {claim_id} evidence {domain_error}")
        if claim.get("confidence") in {"medium", "low"} and not raw.get("known_ambiguities"):
            result.errors.append(f"{path}: medium/low confidence claim {claim_id} requires known_ambiguities")
    seeds = raw.get("search_seeds") or {}
    if not any(seeds.get(target) for target in ("ishtar", "destinypedia", "bungie")):
        result.errors.append(f"{path}: search_seeds must include at least one target")
    if not raw.get("related_entities"):
        result.errors.append(f"{path}: related_entities must be listed")
    markdown = path.with_suffix("").with_suffix(".md")
    if not markdown.exists():
        result.errors.append(f"{path}: missing markdown companion {markdown.name}")
    else:
        text = markdown.read_text(encoding="utf-8")
        for claim in claims:
            marker = f"[claim: {claim.get('id')}]"
            if marker not in text:
                result.warnings.append(f"{markdown}: missing claim marker {marker}")
    result.ok = not result.errors
    return result


def validate_baseline(root: Path | None = None) -> BaselineValidationResult:
    result = BaselineValidationResult(ok=True)
    for path in iter_claim_files(root or baseline_root()):
        result.extend(validate_claims_file(path))
    result.ok = not result.errors
    return result
