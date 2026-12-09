"""Dependency-free HTML extraction with provenance-friendly raw fields."""
from __future__ import annotations
import json
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin, urldefrag

class _Extractor(HTMLParser):
    BLOCKED = {"script", "style", "noscript", "svg"}
    def __init__(self, base_url: str):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.title_parts: list[str] = []
        self.text_parts: list[str] = []
        self.headings: list[str] = []
        self.links: list[str] = []
        self.metadata: dict[str, str] = {}
        self.jsonld: list[Any] = []
        self._tag_stack: list[str] = []
        self._capture: str | None = None
        self._capture_parts: list[str] = []
        self._skip = 0
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in self.BLOCKED: self._skip += 1
        self._tag_stack.append(tag)
        if tag == "title": self._capture = "title"; self._capture_parts = []
        if tag in {"h1","h2","h3","h4"}: self._capture = tag; self._capture_parts = []
        if tag == "meta":
            key = a.get("name") or a.get("property") or a.get("http-equiv")
            if key and a.get("content"): self.metadata[key.lower()] = a["content"].strip()
        if tag == "a" and a.get("href"):
            target, _ = urldefrag(urljoin(self.base_url, a["href"].strip()))
            if target.startswith(("http://","https://")) and target not in self.links: self.links.append(target)
        if tag == "script" and a.get("type","").lower() == "application/ld+json":
            self._capture = "jsonld"; self._capture_parts = []
    def handle_endtag(self, tag: str) -> None:
        if tag in self.BLOCKED: self._skip = max(0, self._skip - 1)
        if self._capture and self._capture == tag:
            value = " ".join(" ".join(self._capture_parts).split())
            if tag == "title": self.title_parts.append(value)
            elif tag.startswith("h"): self.headings.append(value)
            self._capture = None; self._capture_parts = []
        elif self._capture == "jsonld" and tag == "script":
            raw = "".join(self._capture_parts).strip()
            if raw:
                try: self.jsonld.append(json.loads(raw))
                except (ValueError, TypeError): pass
            self._capture = None; self._capture_parts = []
        if self._tag_stack:
            try: self._tag_stack.remove(tag)
            except ValueError: pass
    def handle_data(self, data: str) -> None:
        if self._capture: self._capture_parts.append(data)
        if not self._skip and data.strip(): self.text_parts.append(data.strip())

def extract_html(html: str, base_url: str) -> dict[str, Any]:
    parser = _Extractor(base_url)
    parser.feed(html)
    title = parser.title_parts[0] if parser.title_parts else ""
    return {
        "title": title,
        "description": parser.metadata.get("description", parser.metadata.get("og:description", "")),
        "text": " ".join(" ".join(parser.text_parts).split()),
        "headings": [h for h in parser.headings if h],
        "links": parser.links,
        "metadata": parser.metadata,
        "structured_data": parser.jsonld,
    }
