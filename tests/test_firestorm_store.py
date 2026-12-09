"""SQLite persistence and search tests for FIRESTORM."""
import tempfile
import unittest
from pathlib import Path
from fire.webintel.models import PageRecord
from fire.webintel.store import SQLiteStore

class TestSQLiteStore(unittest.TestCase):
    def test_upsert_and_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "firestorm.db"
            page = PageRecord(url="https://example.com", final_url="https://example.com/",
                status=200, fetched_at="2026-12-09T00:00:00+00:00", content_type="text/html",
                title="Diesel generators", description="Generator suppliers",
                text="Industrial diesel generator supplier in Johannesburg", headings=["Generators"])
            with SQLiteStore(path) as store:
                self.assertEqual(store.upsert([page]), 1)
                self.assertEqual(store.upsert([page]), 1)
                hits = store.search("diesel generator")
                self.assertEqual(len(hits), 1)
                self.assertEqual(hits[0]["title"], "Diesel generators")
                updated = PageRecord(url="https://example.com", final_url="https://example.com/",
                    status=200, fetched_at="2026-12-09T00:01:00+00:00", content_type="text/html",
                    title="Industrial equipment", description="Heavy equipment",
                    text="Industrial machinery and equipment supplier")
                store.upsert([updated])
                self.assertEqual(store.search("diesel generator"), [])
                self.assertEqual(len(store.search("machinery")), 1)
            self.assertTrue(path.exists())

if __name__ == "__main__": unittest.main()
