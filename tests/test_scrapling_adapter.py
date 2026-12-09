"""Optional Scrapling provider tests."""
import unittest
try:
    import scrapling  # noqa: F401
    HAS_SCRAPLING = True
except ImportError:
    HAS_SCRAPLING = False

@unittest.skipUnless(HAS_SCRAPLING, "optional Scrapling dependency is not installed")
class TestScraplingAdapter(unittest.TestCase):
    def test_css_field_extraction(self):
        from fire.webintel.providers.scrapling import extract_fields
        result = extract_fields(
            "<html><body><h1>Catalog</h1><a class='item'>One</a><a class='item'>Two</a></body></html>",
            "https://example.com/",
            {"heading": "h1::text", "items": ".item::text"},
        )
        self.assertEqual(result["heading"], ["Catalog"])
        self.assertEqual(result["items"], ["One", "Two"])

if __name__ == "__main__": unittest.main()
