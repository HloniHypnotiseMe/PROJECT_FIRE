"""Command-line entry point: python -m fire.webintel.cli URL."""
from __future__ import annotations
import argparse
import json
from .crawler import SafeCrawler, write_jsonl

def main() -> int:
    parser = argparse.ArgumentParser(description="FIRESTORM — governed public-web crawler")
    parser.add_argument("url")
    parser.add_argument("--max-pages", type=int, default=50)
    parser.add_argument("--max-depth", type=int, default=2)
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--output", default="reports/firestorm/crawl.jsonl")
    args = parser.parse_args()
    crawler = SafeCrawler(max_pages=args.max_pages, max_depth=args.max_depth, delay=args.delay, timeout=args.timeout)
    pages, errors = crawler.crawl(args.url)
    write_jsonl(args.output, pages, errors)
    summary = {"pages": len(pages), "errors": len(errors), "output": args.output}
    print(json.dumps(summary, indent=2))
    return 0 if pages else 1

if __name__ == "__main__":
    raise SystemExit(main())
