"""Optional Scrapling selector adapter; FIRESTORM retains crawl policy and URL safety."""
from __future__ import annotations
from typing import Mapping

class ProviderUnavailable(RuntimeError):
    pass

def extract_fields(html: str, url: str, selectors: Mapping[str, str], *, adaptive: bool = False, auto_save: bool = False) -> dict[str, list[str]]:
    """Run caller-supplied CSS selectors against HTML using Scrapling.

    This adapter only parses already-fetched HTML. Network access, crawl scope,
    robots policy, redirects and rate limits remain controlled by FIRESTORM.
    """
    try:
        from scrapling import Selector
    except ImportError as exc:
        raise ProviderUnavailable(
            "Scrapling is optional; install requirements-scrapling.txt to enable CSS extraction"
        ) from exc
    document = Selector(content=html, url=url, adaptive=adaptive)
    output: dict[str, list[str]] = {}
    for field, css in selectors.items():
        if not field or not isinstance(css, str) or not css.strip():
            raise ValueError("Each extraction field requires a non-empty CSS selector")
        output[field] = [str(value).strip() for value in document.css(css, adaptive=adaptive, auto_save=auto_save).getall()]
    return output
