"""Typed records emitted by the FIRESTORM crawler."""
from __future__ import annotations
from dataclasses import asdict, dataclass, field
from typing import Any

@dataclass
class PageRecord:
    url: str
    final_url: str
    status: int
    fetched_at: str
    content_type: str
    title: str = ""
    description: str = ""
    text: str = ""
    headings: list[str] = field(default_factory=list)
    links: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)
    structured_data: list[Any] = field(default_factory=list)
    depth: int = 0
    evidence_status: str = "discovered"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class CrawlError:
    url: str
    error: str
    depth: int
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
