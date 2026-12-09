"""Polite, bounded, same-host crawler for public web pages."""
from __future__ import annotations
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from datetime import datetime, timezone
from email.message import Message
from pathlib import Path
from urllib.robotparser import RobotFileParser
from .extract import extract_html
from .models import CrawlError, PageRecord
from .safety import UnsafeTarget, in_scope, normalize_url

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class SafeCrawler:
    def __init__(self, *, max_pages: int = 50, max_depth: int = 2, delay: float = 1.0,
                 timeout: float = 15.0, max_bytes: int = 2_000_000, user_agent: str = "FIRESTORM/0.1 (+respectful-public-data-crawler)"):
        if max_pages < 1 or max_depth < 0 or delay < 0: raise ValueError("Invalid crawl limits")
        self.max_pages, self.max_depth, self.delay = max_pages, max_depth, delay
        self.timeout, self.max_bytes, self.user_agent = timeout, max_bytes, user_agent
        self.opener = urllib.request.build_opener(_NoRedirect)
        self._last_request: dict[str, float] = {}
        self._robots: dict[str, RobotFileParser] = {}

    def _request(self, url: str, *, robots: bool = False, allowed_host: str | None = None) -> tuple[int, Message, bytes, str]:
        current = normalize_url(url)
        if allowed_host and not in_scope(current, allowed_host):
            raise UnsafeTarget("Target is outside the permitted crawl host")
        for _ in range(6):
            host = urllib.parse.urlsplit(current).hostname or ""
            elapsed = time.monotonic() - self._last_request.get(host, 0.0)
            if elapsed < self.delay: time.sleep(self.delay - elapsed)
            req = urllib.request.Request(current, headers={"User-Agent": self.user_agent, "Accept": "text/html,application/xhtml+xml,application/json;q=0.8,*/*;q=0.1"})
            self._last_request[host] = time.monotonic()
            try:
                response = self.opener.open(req, timeout=self.timeout)
                status, headers, body, final = response.status, response.headers, response.read(self.max_bytes + 1), response.geturl()
                response.close()
            except urllib.error.HTTPError as exc:
                status, headers, body, final = exc.code, exc.headers, exc.read(self.max_bytes + 1), current
                if status not in {301,302,303,307,308}: return status, headers, body, final
            if status in {301,302,303,307,308}:
                location = headers.get("Location")
                if not location: return status, headers, body, current
                current = normalize_url(urllib.parse.urljoin(current, location))
                if allowed_host and not in_scope(current, allowed_host):
                    raise UnsafeTarget("Cross-host redirect blocked")
                continue
            if len(body) > self.max_bytes: raise ValueError(f"Response exceeds {self.max_bytes} byte limit")
            return status, headers, body, final
        raise ValueError("Too many redirects")

    def _allowed(self, url: str, root_host: str) -> bool:
        parts = urllib.parse.urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self._robots:
            robots_url = origin + "/robots.txt"
            parser = RobotFileParser(robots_url)
            try:
                status, _, body, _ = self._request(robots_url, robots=True, allowed_host=root_host)
                if status == 200: parser.parse(body.decode("utf-8", errors="replace").splitlines())
                elif status in {401,403} or status >= 500: parser.parse(["User-agent: *", "Disallow: /"])
                else: parser.parse(["User-agent: *", "Disallow:"])
            except Exception:
                parser.parse(["User-agent: *", "Disallow: /"])
            self._robots[origin] = parser
        return self._robots[origin].can_fetch(self.user_agent, url)

    def crawl(self, start_url: str) -> tuple[list[PageRecord], list[CrawlError]]:
        start = normalize_url(start_url)
        root_host = urllib.parse.urlsplit(start).hostname or ""
        queue = deque([(start, 0)])
        queued, visited = {start}, set()
        pages: list[PageRecord] = []
        errors: list[CrawlError] = []
        # Count every attempted URL, including errors, against the page budget.\n        while queue and len(visited) < self.max_pages:
            url, depth = queue.popleft()
            if url in visited: continue
            visited.add(url)
            try:
                if not in_scope(url, root_host): continue
                if not self._allowed(url, root_host):
                    errors.append(CrawlError(url, "Disallowed by robots.txt", depth)); continue
                status, headers, body, final = self._request(url, allowed_host=root_host)
                ctype = headers.get("Content-Type", "").split(";",1)[0].lower()
                if status < 200 or status >= 300:
                    errors.append(CrawlError(url, f"HTTP {status}", depth)); continue
                if ctype not in {"text/html","application/xhtml+xml"}:
                    errors.append(CrawlError(url, f"Skipped content type: {ctype or 'unknown'}", depth)); continue
                data = extract_html(body.decode(headers.get_content_charset() or "utf-8", errors="replace"), final)
                pages.append(PageRecord(url=url, final_url=final, status=status,
                    fetched_at=datetime.now(timezone.utc).isoformat(), content_type=ctype,
                    title=data["title"], description=data["description"], text=data["text"],
                    headings=data["headings"], links=data["links"], metadata=data["metadata"],
                    structured_data=data["structured_data"], depth=depth))
                if depth < self.max_depth:
                    for link in data["links"]:
                        try: target = normalize_url(link)
                        except UnsafeTarget: continue
                        if in_scope(target, root_host) and target not in queued:
                            queued.add(target); queue.append((target, depth + 1))
            except Exception as exc:
                errors.append(CrawlError(url, f"{type(exc).__name__}: {exc}", depth))
        return pages, errors

def write_jsonl(path: str | Path, pages: list[PageRecord], errors: list[CrawlError]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        for page in pages: handle.write(json.dumps({"type":"page", **page.to_dict()}, ensure_ascii=False) + "\n")
        for error in errors: handle.write(json.dumps({"type":"error", **error.to_dict()}, ensure_ascii=False) + "\n")
