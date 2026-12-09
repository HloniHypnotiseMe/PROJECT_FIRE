"""Deterministic tests for FIRESTORM extraction and target safety."""
import unittest
from unittest.mock import patch
from fire.webintel.extract import extract_html
from fire.webintel.safety import UnsafeTarget, in_scope, normalize_url

class TestExtraction(unittest.TestCase):
    def test_extracts_title_text_links_metadata_and_jsonld(self):
        html = '''<html><head><title>Example</title><meta name="description" content="A test"></head>
        <body><h1>Hello</h1><p>Useful content</p><a href="/about#top">About</a>
        <script type="application/ld+json">{"@type":"Organization","name":"Example Ltd"}</script>
        <script>secret_should_not_be_text()</script></body></html>'''
        data = extract_html(html, "https://example.com/")
        self.assertEqual(data["title"], "Example")
        self.assertEqual(data["description"], "A test")
        self.assertIn("Useful content", data["text"])
        self.assertEqual(data["links"], ["https://example.com/about"])
        self.assertEqual(data["structured_data"][0]["name"], "Example Ltd")
        self.assertNotIn("secret_should_not_be_text", data["text"])

class TestSafety(unittest.TestCase):
    def test_rejects_non_http(self):
        with self.assertRaises(UnsafeTarget): normalize_url("file:///etc/passwd")
    def test_rejects_credentials(self):
        with self.assertRaises(UnsafeTarget): normalize_url("https://user:pass@example.com")
    def test_scope_is_exact_host(self):
        self.assertTrue(in_scope("https://example.com/a", "example.com"))
        self.assertFalse(in_scope("https://sub.example.com/a", "example.com"))
    @patch("fire.webintel.safety.socket.getaddrinfo", return_value=[(2,1,6,"",("127.0.0.1",443))])
    def test_blocks_private_addresses(self, _):
        with self.assertRaises(UnsafeTarget): normalize_url("https://example.com")
if __name__ == "__main__": unittest.main()
