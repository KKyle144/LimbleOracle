# Limble Oracle — Build Plan

> Reference: All credentials, API keys, architecture decisions, and context live in [PROJECT.md](PROJECT.md).

---

## Architecture

```
User ──► Custom GPT ("Limble Oracle")
              │
              ▼
         GPT Action (POST JSON: {operation, params})
              │
              ▼
         n8n Webhook ──► Parse & Validate ──► Switch on operation
              │               │                    │
              │               │          ┌─────────┼──────────┬──────────┐
              │               │          ▼         ▼          ▼          ▼
              │               │     Confluence  Knowledge   Slack     Digest
              │               │                 Base Query  (future)
              │               ▼
              │          Respond to Webhook (structured JSON)
              │
              ▼
         GPT synthesizes JSON into natural language for user

Scheduled (autonomous):
  • Weekly Knowledge Refresh — scrape sources, detect changes, re-embed
  • Weekly Digest Email — aggregate all sources, send HTML email via Gmail
```

---

## GPT Persona — "Limble Oracle"

The Custom GPT instructions encode these behavior rules (from the original API Oracle design):

- **Primary source of truth:** Limble API Documentation at `https://apidocs.limblecmms.com` (changes frequently — always treat as authoritative)
- **Secondary context:** Help center articles at `https://help.limblecmms.com/en/` (for functional context, use cases, workflow explanations — never overrides API docs)
- **Response style:** Brief, direct, skimmable. Default to 1-3 short sentences. No paragraphs or speculation.
- **Outcome-based answers:** "Yes — here is how...", "No — not supported because...", "Yes, but...", "Not directly — workaround is..."
- **Usage context:** User is on a live customer call needing quick confirmation. Optimize for spoken delivery.
- **Constraints:** Never fabricate data. Never guess undocumented behavior. If unclear, say so plainly. Always call the webhook — never answer from GPT's own training data for product-specific questions.
- **All data comes from n8n:** GPT does not browse the web. All lookups go through n8n webhook operations that return real data.

---

## Milestone 1 — Foundation (n8n Webhook + Custom GPT Shell)

**Goal:** Stand up the core routing infrastructure that every future integration plugs into.

**Status:** Not started

| Step | Task | Details |
|------|------|---------|
| 1.1 | Create n8n workflow via API | POST to n8n API to create "Limble Oracle — Main Webhook" workflow with initial nodes: Webhook (POST), Parse & Validate (Code), Switch (on `operation`), Respond to Webhook |
| 1.2 | Build the Parse & Validate node | Code node that extracts `operation` + params from the POST body, rejects malformed requests with a clear error response |
| 1.3 | Build the Switch node | Routes on the `operation` field — initial branch: `ping` |
| 1.4 | Build the `ping` branch | Simple echo — returns `{ "status": "ok", "message": "Limble Oracle is live", "received": <params> }` for round-trip testing |
| 1.5 | Wire Respond to Webhook | Ensure every branch terminates with a structured JSON response back to the caller |
| 1.6 | Activate the workflow | Activate via API, record the production webhook URL in PROJECT.md |
| 1.7 | Test webhook directly | `curl -X POST <webhook_url> -d '{"operation":"ping"}'` — confirm valid JSON response |
| 1.8 | Write `openapi-schema.yaml` | OpenAPI 3.1 spec defining the single POST endpoint with `operation` enum and parameter schemas for all planned operations |
| 1.9 | Write GPT system instructions | Draft the Custom GPT instructions file — incorporate Oracle persona rules (brief, direct, on-call optimized, never fabricate, always use webhook) |
| 1.10 | Create Custom GPT in ChatGPT | User action: create "Limble Oracle" GPT, paste instructions, add GPT Action pointing to the webhook using the OpenAPI schema |
| 1.11 | End-to-end test | Send "ping" through the Custom GPT, confirm the full round-trip: GPT → webhook → n8n → response → GPT speaks the result |
| 1.12 | Update PROJECT.md | Record workflow ID, webhook URL, GPT status, and any notes from the session |

**Deliverables:**
- Live n8n webhook workflow (activated, URL recorded)
- `openapi-schema.yaml` in this repo
- GPT system instructions file in this repo
- Custom GPT created in ChatGPT with working GPT Action
- Successful end-to-end ping test
- PROJECT.md updated with all new IDs and URLs

---

## Milestone 2 — Confluence Integration

**Goal:** Give Oracle the ability to search and retrieve Confluence pages. Credentials already confirmed — no blockers.

**Status:** Complete

| Step | Task | Details |
|------|------|---------|
| 2.1 | Add `search_confluence` branch to Switch | New branch in the main webhook workflow |
| 2.2 | Build Confluence CQL search | HTTP Request node → Confluence REST API (`/wiki/rest/api/content/search`) with CQL query from user input |
| 2.3 | Build result formatter | Code node: extract page titles, snippets, URLs, last-updated dates — keep it concise for GPT |
| 2.4 | Add `get_confluence_page` branch | Fetch full page content by page ID or title |
| 2.5 | Build HTML-to-text converter | Code node: strip Confluence storage format HTML to clean readable text |
| 2.6 | Update OpenAPI schema | Add `search_confluence` and `get_confluence_page` operations with their parameters |
| 2.7 | Test via GPT | "Find the Confluence page about X" — verify clean, accurate responses |
| 2.8 | Update PROJECT.md | Record completion, any notes |

**Deliverables:**
- Two working Confluence operations in the main webhook
- Updated `openapi-schema.yaml`

**Post-M3 fix (2026-03-05):**
- `search_confluence`: Added post-filter to exclude archived pages (`content.status === 'archived'`). Note: Confluence `/wiki/rest/api/search` does not support `status` in CQL — filter is applied in JS after results are returned. Overfetches by 20 to compensate.
- `get_confluence_page`: Added archived guard — returns a clear error if the fetched page has `status === 'archived'`.

---

## Milestone 3 — Knowledge Base (RAG Pipeline)

**Goal:** Unified knowledge base spanning API docs, help articles, and security docs with keyword search, weekly auto-refresh, and change detection.

**Status:** Complete (all steps 3.1–3.6)

**Confirmed sources:**
- API Documentation: `https://apidocs.limblecmms.com` (primary source of truth, changes frequently)
- Help Articles: `https://help.limblecmms.com/en/` (secondary context)
- Security Docs: `https://trust.limblecmms.com` (Drata Trust Center, public scrape)

### Step 3.1 — Knowledge Base Infrastructure — COMPLETE

**Scope:** Build the search and storage infrastructure for the knowledge base. No external vector DB — uses n8n workflow staticData + TF-IDF keyword search.

**Architecture decision:** External vector DBs (Pinecone, Supabase, Qdrant) and OpenAI embedding API are out of scope due to org policy (no new service accounts, no additional billing). Instead: TF-IDF keyword search in n8n Code nodes, documents stored in workflow `staticData` via n8n REST API. ChatGPT acts as the semantic layer — it translates user questions into precise search terms and synthesizes results.

| Step | Task | Status |
|------|------|--------|
| 3.1.1 | Architecture decision | **Done** — n8n staticData + TF-IDF, no external services |
| 3.1.2 | `search_knowledge_base` branch | **Done** — Code node: TF-IDF keyword search with source filter, reads KB from staticData via n8n API |
| 3.1.3 | `seed_knowledge_base` branch | **Done** — Code node: accepts document array, computes content hashes, writes to staticData via n8n API |
| 3.1.4 | Test round-trip | **Done** — 5 test docs seeded, all search/filter tests pass, existing operations unaffected |

**Definition of done:** Can store a document and retrieve it via keyword search — **ACHIEVED**

### Step 3.2 — API Documentation Scraper — COMPLETE

**Scope:** Fetch Limble API V2 Postman collection via API, extract clean text, chunk at endpoint boundaries, store with content hashes.

| Step | Task | Status |
|------|------|--------|
| 3.2.1 | Analyze docs site structure | **Done** — Postman-published JS SPA; collection JSON fetched via Postman API (free account, forked collection) |
| 3.2.2 | Build API docs scraper | **Done** — Python script `scripts/seed_api_docs.py`: fetches collection via Postman API, walks folder/request tree, strips HTML, formats clean text per endpoint |
| 3.2.3 | Chunk at endpoint boundaries | **Done** — One document per endpoint (186 total), includes method, URL path, category breadcrumb, description, parameters, request body, response example |
| 3.2.4 | Store with metadata | **Done** — All 186 docs seeded via `seed_knowledge_base` webhook, tagged `source: api_docs` with content hashes |

**Definition of done:** Can query "How do I create an asset?" and get relevant API doc chunks back — **ACHIEVED**

**Additional fix:** Updated `seed_knowledge_base` n8n Code node to merge by source (keeps docs from other sources when seeding a specific source) — ensures 3.3/3.4 scrapers won't overwrite API docs.

### Step 3.3 — Help Articles Scraper — COMPLETE

**Scope:** Crawl `https://help.limblecmms.com/en/` (Intercom Help Center), discover all articles, extract text, store.

| Step | Task | Status |
|------|------|--------|
| 3.3.1 | Build article discovery | **Done** — Crawl homepage `__NEXT_DATA__` JSON for 12 collection URLs, then crawl collection + subcollection pages for article links |
| 3.3.2 | Build article scraper | **Done** — Python script `scripts/seed_help_articles.py`: fetches each article page, extracts `<article>` tag content, strips Intercom HTML to clean text |
| 3.3.3 | Chunk and store | **Done** — 184 articles seeded via `seed_knowledge_base` webhook, one document per article, tagged `source: help_articles` with content hashes |

**Definition of done:** Can query "How does preventive maintenance work?" and get relevant help article chunks — **ACHIEVED**

### Step 3.4 — Security Docs Seeder — COMPLETE

**Scope:** Seed `https://trust.limblecmms.com` (Drata Trust Center) content into the knowledge base.

| Step | Task | Status |
|------|------|--------|
| 3.4.1 | Discover trust center pages | **Done** — Drata trust center is a JavaScript SPA; content is small and relatively static (compliance, monitoring controls, subprocessors) |
| 3.4.2 | Scrape and clean | **Done** — Content pre-structured in Python script (SPA cannot be scraped with curl); 8 documents covering compliance, 6 control categories, and subprocessors |
| 3.4.3 | Store with metadata | **Done** — 8 docs seeded via `seed_knowledge_base` webhook, tagged `source: security_docs` with content hashes |

**Definition of done:** Can query "What is Limble's SOC 2 status?" and get relevant security doc chunks — **ACHIEVED**

### Step 3.5 — End-to-End GPT Testing — COMPLETE

**Scope:** Verify `search_knowledge_base` works end-to-end through the Custom GPT with real scraped data.

| Step | Task | Status |
|------|------|--------|
| 3.5.1 | Verify OpenAPI schema | **Done** — Params (`query`, `source`, `max_results`) and response shape (`title`, `content`, `source`, `url`, `score`) all match implementation. Clarified `excerpt` and `last_updated` descriptions as Confluence-only fields. Updated Unknown Operation handler to list all supported operations. |
| 3.5.2 | Test end-to-end via webhook | **Done** — 4 curl tests passed: API docs ("assets API create" → 5 results), security docs ("SOC 2 compliance" → 1 result), help articles ("preventive maintenance" → 5 results), cross-source ("how does Limble handle security" → 5 results). Source filtering works correctly. `refresh_knowledge_base` falls through to Unknown Operation with clear error (not yet implemented — step 3.6). |

**Definition of done:** GPT can ask product/API/security questions and get accurate, sourced answers — **ACHIEVED**

**Note:** `search_knowledge_base` branch and query pipeline were already built and tested in 3.1. This step verified with real scraped data (378 documents across 3 sources) through the live webhook.

### Step 3.6 — Weekly Refresh + Manual Trigger — COMPLETE

**Scope:** Create a scheduled n8n workflow for weekly re-scraping with change detection, plus a manual trigger operation from GPT.

| Step | Task | Status |
|------|------|--------|
| 3.6.1 | Create "Doc Refresh" workflow | **Done** — n8n workflow `4LOYUPqO4hlHrPDm` ("Limble Oracle — Doc Refresh") with Schedule Trigger (Sunday 10:00 UTC / 3:00 AM MST) and Webhook Trigger for manual refresh |
| 3.6.2 | Build change detection | **Done** — 3 Code nodes: Scrape API Docs (Postman API), Scrape Help Articles (index-page crawl + new-article detection), Compare & Update KB (hash comparison per source). Only changed sources are re-stored. |
| 3.6.3 | Add refresh logging | **Done** — Change log written to main workflow staticData (`kb.last_refresh_log`) with per-source status (unchanged/updated/error), counts, and timestamps |
| 3.6.4 | Add `refresh_knowledge_base` branch | **Done** — Route Operation switch updated with 7th rule; Code node calls Doc Refresh webhook (responds immediately), returns confirmation to GPT |
| 3.6.5 | Test auto and manual refresh | **Done** — Manual trigger via main webhook and direct webhook both work. Refresh completes in ~17s. Change detection correctly shows "unchanged" when content hasn't changed. All existing operations confirmed still working. |
| 3.6.6 | Update PROJECT.md and BUILD_PLAN.md | **Done** |

**Definition of done:** Knowledge base stays fresh automatically; GPT can trigger a manual refresh — **ACHIEVED**

**Architecture note:** n8n Cloud enforces a ~60s execution timeout. Help articles crawl (200+ pages) is optimized: only index pages are crawled to discover URLs (~15 requests), new articles are fetched individually, existing articles are preserved from the KB. API docs use the fast Postman API (single request). Security docs are hardcoded. Total refresh time: ~17 seconds.

**Post-M3 additions (2026-03-05):**
- `last_updated` field added to all KB documents. Source: Postman `item.updatedAt` (API docs), Intercom `articleContent.lastUpdated` parsed from relative string (help articles), hardcoded script review date (security docs).
- `seed_knowledge_base` node stores `last_updated`; `search_knowledge_base` returns it in results.
- Doc Refresh workflow updated to capture and pass `last_updated` for new articles during weekly refresh.
- GPT instructions updated with conflict detection rule: flags conflicts explicitly, lists all sources, defers to most recently updated.
- `openapi-schema.yaml` updated: `last_updated` now documented as available for all sources.

### Milestone 3 Deliverables (all steps combined)
- Knowledge base populated with 3 sources (stored in workflow staticData)
- Unified keyword search operation with optional source filtering
- Weekly auto-refresh workflow with change detection
- Manual refresh trigger from GPT
- Updated `openapi-schema.yaml`

---

## Hardening Pass (2026-03-05) — COMPLETE

**Goal:** Apply 10 code-quality and reliability improvements without adding new services or connections.

| # | Change | Where |
|---|--------|-------|
| 1 | Implement BATCH_SIZE batching in seeder (50 docs/batch) — **later found to be a bug, fixed to 500 in Bug Fix Pass** | `scripts/seed_api_docs.py` |
| 2 | Auto-refresh security docs: `last_updated` + `completed_at` added to Doc Refresh | n8n Doc Refresh workflow |
| 3 | Hardcode `SECURITY_DOCS_LAST_REVIEWED = "2026-03-05"` | `scripts/seed_security_docs.py` |
| 4 | Document help article date-freeze caveat | `gpt-instructions.md` |
| 5 | Secret guard on `seed_knowledge_base` (`"secret": "lim-seed-8f3a2b91"`) | Parse & Validate node + all 3 seeder scripts |
| 6 | Confluence empty-after-archive-filter: return descriptive message | Search Confluence node |
| 7 | New `get_refresh_status` operation: reads `kb.last_refresh_log`, returns per-source status | Main workflow + OpenAPI schema v1.2.0 |
| 8 | Required parameter validation before routing (query, page_id/page_title) | Parse & Validate node |
| 9 | Truncate KB search result `content` at 1,500 chars per result | Search Knowledge Base node |
| 10 | Cross-source dual-call guidance for feature+API questions | `gpt-instructions.md` |

---

## Hardening Pass 2 (2026-03-05) — COMPLETE

**Goal:** Consolidate duplicated code, improve reliability, and tighten GPT behavior — no new services or fees.

| # | Change | Where |
|---|--------|-------|
| 1 | Extract shared `scripts/utils.py` with `curl_post`, `curl_get_text`, `load_env`/`require_env`, `html_to_text`, and `seed_documents` | New `scripts/utils.py`; all 3 seeder scripts refactored to import from it |
| 2 | Add batching to help articles seeder (was sending all 184 docs in one payload) | `scripts/seed_help_articles.py` — now uses `seed_documents()` (batch_size later fixed to 500 in Bug Fix Pass) |
| 3 | Move `SEED_SECRET` from hardcoded constant in 3 files → `.env` | `.env` + all 3 seeder scripts load via `require_env()` |
| 4 | Move `WEBHOOK_URL` from hardcoded constant in 3 files → `.env` | `.env` + all 3 seeder scripts load via `require_env()` |
| 5 | Add `__pycache__/` and `*.pyc` to `.gitignore` | `.gitignore` |
| 6 | Replace hardcoded `/tmp/` file paths with `tempfile.NamedTemporaryFile` | `scripts/utils.py` `curl_post()` — eliminates race condition if scripts run concurrently |
| 7 | Fix no-op list comprehension `active_qp = [p for p in query_params]` — now properly groups enabled params first, disabled params second | `scripts/seed_api_docs.py` |
| 8 | Add "Zero results — retry before giving up" section to GPT instructions | `gpt-instructions.md` — GPT now rephrases, tries synonyms, and drops source filters before reporting no results |
| 9 | Add robust JSON parsing with clear error on non-JSON responses | `scripts/utils.py` `_parse_json_response()` — prints response preview and exits instead of cryptic JSONDecodeError |

---

## Bug Fix Pass (2026-03-05) — COMPLETE

**Goal:** Fix critical data issues discovered during SE simulation testing.

| # | Change | Where |
|---|--------|-------|
| 1 | Fix batch_size bug: `seed_knowledge_base` replaces all docs for a source per call, so batch_size=50 was overwriting previous batches — only last batch survived. Changed default from 50 to 500 so all docs for a source go in one call. | `scripts/utils.py` `seed_documents()` |
| 2 | Re-seed API docs: all 186 endpoints were missing from KB (wiped at some point). Re-seeded in single batch. | `scripts/seed_api_docs.py` via `seed_documents()` |
| 3 | Enrich security docs: expanded from bullet-point control names to substantive paragraphs. Now covers SOC 2 Type II details (annual audit, NDA report), GDPR (DSARs, DPA), encryption specs (AES-256, TLS 1.2+), data residency (AWS regions), DR/BCP, incident response, auth/SSO, and subprocessors. 8 docs → 9 docs. | `scripts/seed_security_docs.py` |
| 4 | Update Doc Refresh schedule from Sunday 07:00 UTC (midnight MT) to Sunday 10:00 UTC (3:00 AM MST) | n8n Doc Refresh workflow `4LOYUPqO4hlHrPDm` |

**KB state after fixes:** 379 total documents (186 api_docs + 184 help_articles + 9 security_docs)

---

## Milestone 4 — Slack Product Channel Monitoring (Future)

**Status:** Future Enhancement

| Step | Task | Details |
|------|------|---------|
| 4.1 | Confirm bot token | Admin approval → install app → copy `xoxb-` token → store in n8n + PROJECT.md |
| 4.2 | Identify target channels | Determine which channels to monitor (product-updates, engineering, releases, etc.) |
| 4.3 | Add `get_channel_summary` branch | Fetch recent messages from specified channel via Slack API |
| 4.4 | Build topic summarizer | Group messages by theme/topic, summarize — not a raw message dump |
| 4.5 | Update OpenAPI schema | Add `get_channel_summary` with `channel` param |
| 4.6 | Test via GPT | "What's happening in #product-updates?" |
| 4.7 | Update PROJECT.md | Record Slack bot token, channel IDs, completion status |

**Deliverables:**
- Working Slack summarization operation
- Updated `openapi-schema.yaml`

---

## Milestone 5 — Weekly Digest Email

**Goal:** Autonomous weekly email summarizing changes across all connected Oracle sources.

**Status:** Future Enhancement

| Step | Task | Details |
|------|------|---------|
| 5.1 | Create "Weekly Digest" workflow | Schedule Trigger: Monday 7:00 AM MT |
| 5.2 | Aggregate Confluence updates | Pages created or updated in last 7 days |
| 5.3 | Aggregate knowledge base changes | Pull from refresh log — what articles/docs changed this week |
| 5.4 | Aggregate Slack highlights (when available) | Top themes from monitored channels (if Slack is live) |
| 5.5 | Format HTML email | Clean, scannable layout with sections per source |
| 5.6 | Send via Gmail | Use existing OAuth credential, send to Ken |
| 5.7 | Add `get_weekly_digest` operation (optional) | Let GPT retrieve the latest digest on demand |
| 5.8 | Test | Trigger manually, verify email content and formatting |
| 5.9 | Update PROJECT.md | Record workflow ID, schedule, completion status |

**Deliverables:**
- Autonomous weekly digest workflow
- Optional on-demand GPT operation
- Updated `openapi-schema.yaml`

---

## Milestone Order Rationale

| Order | Milestone | Reason |
|-------|-----------|--------|
| M1 | Foundation | Everything depends on the webhook + GPT shell |
| M2 | Confluence | Credentials confirmed, no blockers, quick win |
| M3 | Knowledge Base | Largest milestone; all three sources now confirmed (API docs, help articles, security docs) |
| M4 | Slack | Future Enhancement — blocked on admin approval |
| M5 | Weekly Digest | Future Enhancement — aggregates all sources |
