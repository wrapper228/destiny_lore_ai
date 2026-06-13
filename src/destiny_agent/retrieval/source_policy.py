from __future__ import annotations

from urllib.parse import urlparse

RUNTIME_DOMAINS = {
    "ishtar": {"www.ishtar-collective.net", "ishtar-collective.net"},
    "destinypedia": {"www.destinypedia.com", "destinypedia.com"},
}


def source_site_for_url(url: str) -> str | None:
    host = urlparse(url).netloc.lower()
    for site, domains in RUNTIME_DOMAINS.items():
        if host in domains:
            return site
    return None


def assert_runtime_url(url: str, expected_site: str | None = None) -> str:
    site = source_site_for_url(url)
    if site is None:
        raise ValueError(f"URL is outside runtime source policy: {url}")
    if expected_site and site != expected_site:
        raise ValueError(f"URL site mismatch: expected {expected_site}, got {site}")
    return site
