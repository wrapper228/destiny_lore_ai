from __future__ import annotations

from urllib.parse import urlparse


REQUIRED_EVIDENCE_FIELDS = {"source_url", "source_title", "source_site", "source_type"}
SOURCE_DOMAINS = {
    "ishtar": {"www.ishtar-collective.net", "ishtar-collective.net"},
    "destinypedia": {"www.destinypedia.com", "destinypedia.com"},
    "bungie_official": {"www.bungie.net", "bungie.net", "help.bungie.net", "press.bungie.com"},
}


def missing_evidence_fields(evidence: dict) -> list[str]:
    return sorted(field for field in REQUIRED_EVIDENCE_FIELDS if not evidence.get(field))


def source_domain_error(evidence: dict) -> str | None:
    source_site = evidence.get("source_site")
    source_url = evidence.get("source_url")
    if not source_site or not source_url:
        return None
    if source_site not in SOURCE_DOMAINS:
        return f"invalid source_site {source_site!r}"
    host = urlparse(str(source_url)).netloc.lower()
    if host not in SOURCE_DOMAINS[source_site]:
        return f"source_site {source_site!r} does not match URL host {host!r}"
    return None
