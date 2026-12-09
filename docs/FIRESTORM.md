# FIRESTORM — Web Intelligence Engine

FIRESTORM is the governed public-web collection subsystem of PROJECT FIRE. It is an isolated module under `fire/webintel`; PROJECT FIRE remains the mission, agent-selection, evaluation and memory layer.

## Current implementation (0.1)
- Bounded breadth-first crawling with page and depth ceilings.
- Exact-host scope by default; no implicit subdomain expansion.
- `robots.txt` evaluation and configurable per-host request delay.
- HTTP(S)-only URL validation, public-IP DNS checks, redirect revalidation and non-standard-port blocking.
- Response-size and timeout limits.
- HTML title, description, metadata, headings, text, links and JSON-LD extraction.
- Optional Scrapling CSS-selector extraction adapter for already-fetched HTML (`requirements-scrapling.txt`), including opt-in adaptive selector learning; FIRESTORM retains control of network access and crawl policy.
- JSONL output with page/error records and UTC fetch timestamps.
- Optional SQLite evidence store with FTS5 full-text search (and LIKE fallback when FTS5 is unavailable).
- Standard-library runtime; no new mandatory dependency.

## Run
```bash
python -m fire webintel https://example.com --max-pages 40 --max-depth 2 --delay 1.5 --database data/firestorm.sqlite3
python -m fire websearch "diesel generator" --database data/firestorm.sqlite3 --limit 20
# Standalone module form is also available:
python -m fire.webintel.cli https://example.com --max-pages 40 --max-depth 2 --delay 1.5
```

Output defaults to `reports/firestorm/crawl.jsonl`.

## Architecture and provider plan
FIRESTORM uses a provider-adapter boundary. Scrapling is the preferred candidate for adaptive parsing/fetching after its exact dependency pin, runtime, security posture and integration tests are verified. Firecrawl, Scrapy, Crawlee and Browser Use remain separately evaluated provider candidates; their complete repositories are not copied into PROJECT FIRE. Upstream licenses and exact commits must be recorded before any code reuse. Firecrawl is treated as an external service/optional provider, not vendored source.

## Safety boundary
This first implementation is for public, authorized web data. It does not attempt login bypass, CAPTCHA solving, paywall circumvention, credential collection, or evasion of access controls. It blocks non-public IP targets, checks robots policy, rate-limits requests, stays on the exact starting hostname, limits redirects and response sizes, and records failures instead of hiding them. Robots directives are a crawl policy input, not a substitute for applicable law, terms, or permission.

## Evidence status
The source implementation and deterministic unit tests are present. Scrapling CSS extraction is optional and is exercised when the optional dependency is installed. Runtime integration against live websites, scale benchmarks, production deployment, provider adapters, persistence/search indexing, UI, distributed workers and C6 registry promotion remain NOT VERIFIED / NOT LIVE until separately evidenced.
