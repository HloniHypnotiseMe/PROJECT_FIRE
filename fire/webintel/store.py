"""SQLite persistence and full-text search for FIRESTORM crawl evidence."""
from __future__ import annotations
import json
import sqlite3
from pathlib import Path
from typing import Any
from .models import PageRecord

class SQLiteStore:
    def __init__(self, path: str | Path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS pages (
                id INTEGER PRIMARY KEY,
                url TEXT NOT NULL,
                final_url TEXT NOT NULL UNIQUE,
                status INTEGER NOT NULL,
                fetched_at TEXT NOT NULL,
                content_type TEXT NOT NULL,
                title TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                text TEXT NOT NULL DEFAULT '',
                headings_json TEXT NOT NULL DEFAULT '[]',
                links_json TEXT NOT NULL DEFAULT '[]',
                metadata_json TEXT NOT NULL DEFAULT '{}',
                structured_data_json TEXT NOT NULL DEFAULT '[]',
                depth INTEGER NOT NULL DEFAULT 0,
                evidence_status TEXT NOT NULL DEFAULT 'discovered'
            )
        """)
        self.fts_available = True
        try:
            self.db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS pages_fts USING fts5(title, description, text, content='pages', content_rowid='id')")
        except sqlite3.OperationalError:
            self.fts_available = False
        self.db.commit()

    def upsert(self, pages: list[PageRecord]) -> int:
        count = 0
        with self.db:
            for p in pages:
                existing = self.db.execute("SELECT id FROM pages WHERE final_url=?", (p.final_url,)).fetchone()
                values = (p.url,p.final_url,p.status,p.fetched_at,p.content_type,p.title,p.description,p.text,
                    json.dumps(p.headings,ensure_ascii=False),json.dumps(p.links,ensure_ascii=False),
                    json.dumps(p.metadata,ensure_ascii=False),json.dumps(p.structured_data,ensure_ascii=False),
                    p.depth,p.evidence_status)
                if existing:
                    row_id = existing["id"]
                    if self.fts_available:
                        self.db.execute("DELETE FROM pages_fts WHERE rowid=?", (row_id,))
                    self.db.execute("""UPDATE pages SET url=?,status=?,fetched_at=?,content_type=?,title=?,description=?,text=?,
                        headings_json=?,links_json=?,metadata_json=?,structured_data_json=?,depth=?,evidence_status=? WHERE id=?""",
                        (p.url,p.status,p.fetched_at,p.content_type,p.title,p.description,p.text,
                         values[8],values[9],values[10],values[11],p.depth,p.evidence_status,row_id))
                    if self.fts_available:
                        self.db.execute("INSERT INTO pages_fts(rowid,title,description,text) VALUES(?,?,?,?)",
                                        (row_id,p.title,p.description,p.text))
                else:
                    cur = self.db.execute("""INSERT INTO pages(url,final_url,status,fetched_at,content_type,title,description,text,
                        headings_json,links_json,metadata_json,structured_data_json,depth,evidence_status)
                        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", values)
                    row_id = cur.lastrowid
                    if self.fts_available:
                        self.db.execute("INSERT INTO pages_fts(rowid,title,description,text) VALUES(?,?,?,?)",
                                        (row_id,p.title,p.description,p.text))
                count += 1
        return count

    def search(self, query: str, limit: int = 20) -> list[dict[str, Any]]:
        if not query.strip(): return []
        limit = max(1,min(int(limit),100))
        if self.fts_available:
            terms = [t.replace('"','""') for t in query.split() if t.strip()]
            match = " AND ".join(f'"{t}"' for t in terms)
            rows = self.db.execute("""SELECT p.url,p.final_url,p.title,p.description,p.fetched_at,
                snippet(pages_fts,2,'[',']','…',18) AS excerpt
                FROM pages_fts JOIN pages p ON p.id=pages_fts.rowid
                WHERE pages_fts MATCH ? ORDER BY rank LIMIT ?""",(match,limit)).fetchall()
        else:
            needle = f"%{query}%"
            rows = self.db.execute("""SELECT url,final_url,title,description,fetched_at,
                substr(text,1,240) AS excerpt FROM pages
                WHERE title LIKE ? OR description LIKE ? OR text LIKE ? ORDER BY fetched_at DESC LIMIT ?""",
                (needle,needle,needle,limit)).fetchall()
        return [dict(row) for row in rows]

    def close(self) -> None:
        self.db.close()

    def __enter__(self): return self
    def __exit__(self, *_): self.close()
