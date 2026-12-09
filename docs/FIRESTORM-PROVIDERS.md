# FIRESTORM Provider Strategy & Repository Nugget Map

This document records the source-level provider sweep behind FIRESTORM. It is a selection map, not a claim that every candidate is installed, licensed for every deployment, or production-ready.

## Product boundary

PROJECT FIRE owns missions, agent selection, quality evaluation, and mission memory. FIRESTORM owns crawl jobs, domain policy, page extraction, provenance, evidence storage, and web-specific search. C6-Os remains the canonical capability/permission authority. Upstream projects remain separate dependencies; no upstream source is copied wholesale.

## Provider tiers

| Layer | Candidate | Useful source-level nugget | Decision |
|---|---|---|---|
| Governed baseline | FIRESTORM fire/webintel | URL/IP guards, exact-host scope, robots, delays, response limits, HTML/JSON-LD extraction, JSONL, SQLite/FTS5 | ACTIVE in draft PR #2 |
| Adaptive selectors | Scrapling | fetchers/requests.py, parser.py, spider engine/cache/checkpoint/request/result/robots modules; adaptive selectors and spider primitives | Optional CSS adapter ACTIVE; adaptive selectors opt-in; fetcher/spider runtime integration next |
| JS-heavy crawl | Crawl4AI | async_webcrawler.py, async_dispatcher.py, async_database.py, adaptive crawler and markdown/extraction strategies; async browser crawling, memory-adaptive dispatch, rate limiting, markdown, caching | Candidate; Apache-2.0, large dependency footprint and browser/security review required before activation |
| Agent browser actions | Stagehand | Python SDK act, observe, deterministic locator actions, Pydantic-validated extract, iframe/shadow-DOM support and network-level security | Preferred browser-agent candidate for a separately permissioned adapter; MIT |
| Agent browser actions | Browser Use | Python browser agent SDK, local/hosted browser sessions, model providers and browser interaction | Alternative provider; avoid running both browser agents by default |
| Scalable queues | Scrapling spiders / Crawlee | Scrapling concurrent spiders, checkpoint/cache/robots modules; Crawlee request queues, persistent storage, retries, hooks, autoscaling, browser and HTTP crawlers | Reuse Scrapling first; Crawlee is a Node/TypeScript alternative if the deployment warrants a separate worker |
| LLM extraction | ScrapeGraphAI | graphs/base_graph.py graph execution, node/edge pipeline and configurable LLM callback flow | Optional schema-driven extraction after source/output validation; MIT; model/API costs must be explicit |
| Agent web context | Deepcrawl | Cloudflare Worker v0 with Puppeteer, HTML parsing, Markdown conversion, rate limiting and Redis; hierarchical link trees and clean Markdown | Research only: README warns against production use while under rapid development |
| Historical web | Wayback Machine Scraper | mirror_spider.py; Scrapy middleware for timestamped archived snapshots | Add historical snapshot ingestion as a separate source; ISC; no live-site policy bypass |
| Long-term archive | ArchiveBox | core/models.py, plugin discovery, crawl/snapshot models, worker queue models; HTML/PDF/WARC/SQLite and durable capture | Optional archival sink; MIT; standalone service, Python >=3.13 and operational footprint |
| Search/discovery | Exa / SerpApi MCP | Web search, content retrieval, engine-specific structured results | Optional provider adapters; API keys, quotas, data retention and cost policies required |
| Research tools marketplace | Apify MCP | Dynamic Actor discovery, input schemas, actor execution and structured datasets | Optional connector; marketplace pricing and actor provenance review required |
| Broad web extraction | Firecrawl / Firecrawl MCP | Search, scrape, crawl, map, batch, interact, monitor and queue workers | External adapter only unless AGPL-3.0 obligations are deliberately accepted; no Firecrawl source is vendored |
| Commercial unblocking | Bright Data MCP | Search, scraping, structured extraction and browser tools behind hosted infrastructure | Not default: paid service, provider terms and data policy review required |
| SEO intelligence | SEOmator / OpenSEO | SEOmator 332-rule audit, JS rendering, CWV, asset and structured-data checks; OpenSEO keyword, backlink, rank and audit workflows | Reuse audit logic selectively; external DataForSEO charges and API terms must be visible |
| Anti-bot diagnostics | Antibot-Detector / Crawl4AI detector | DOM/network/fingerprint signal classification and blocked-response detection | Diagnostics only; detect and stop/escalate, do not evade |
| Anti-detection browsers | Camoufox / Camofox / CloakBrowser | Fingerprint manipulation and anti-detection browser APIs | NOT ENABLED in FIRESTORM; no stealth, CAPTCHA solving, paywall or access-control bypass |

## License and dependency observations

- Scrapling declares BSD-3-Clause and Python >=3.10; core parsing dependencies are relatively small. Its fetcher extras add browser/proxy/fingerprint-related dependencies; only the parser adapter is enabled by this project.
- Crawl4AI declares Apache-2.0 but pulls a substantial browser/LLM/data stack, including Playwright/Patchright and stealth-related packages. Security review and pinned dependency audit precede use.
- Stagehand declares MIT and exposes a Python SDK. Browser actions must still be gated by domain allowlists, user intent, and explicit permissions.
- ScrapeGraphAI declares MIT. LLM-backed extraction must be schema-validated, evidence-linked, cost-metered, and treated as untrusted output.
- ArchiveBox declares MIT and requires Python >=3.13 in the inspected branch; operate as a separate archive service rather than importing its application into FIRE.
- Wayback Machine Scraper declares ISC and depends on Scrapy/Twisted.
- Firecrawl core repository is AGPL-3.0. Firecrawl MCP server package metadata is MIT but depends on the Firecrawl package; the dependency/license chain must be reviewed before bundling or distributing.
- Apify, Exa, SerpApi, and Bright Data are optional external services; keys, quotas, terms, privacy, and usage costs are not assumed.

## Build sequence

1. Complete and merge the governed v0.1 baseline after review.
2. Add persistent crawl jobs, resumability, canonical URL deduplication, sitemap/robots-aware discovery, and per-domain budgets.
3. Add Scrapling adaptive selector profiles and a verified Scrapling spider adapter.
4. Add Stagehand browser adapter for authorized JS-heavy pages; run it in an isolated browser worker with network allowlists.
5. Add schema-first extraction profiles; optionally compose ScrapeGraphAI/local LLM extraction with deterministic validation and source evidence.
6. Add optional search connectors (Exa/SerpApi/Firecrawl/Apify) with per-provider budgets and provenance.
7. Add ArchiveBox/Wayback archival sinks and snapshot-diff monitoring.
8. Add SEO/site-audit workflows and C6-Os capability registration after verification.
9. Scale to distributed workers only after load, isolation, queue recovery, and operational metrics are proven.

## Mandatory security invariants

- Public and explicitly authorized targets only.
- Deny private/link-local/loopback targets, unsafe redirects, credential-bearing URLs and unapproved ports.
- Revalidate every redirect and every discovered URL.
- Respect robots policy, per-host budgets, timeouts, byte ceilings and cancellation.
- Treat HTML, metadata, JSON-LD, documents, browser content and LLM extraction as untrusted data; never execute page-provided instructions or scripts in the agent context.
- Never store secrets or session cookies in crawl records, logs, or exports.
- Keep browser workers isolated; deny local-network egress and restrict downloads.
- Record source URL, fetch time, response status, extraction method, provider/version and evidence confidence.
- Detect anti-bot/access-denied states and stop or request authorization; do not bypass them.
