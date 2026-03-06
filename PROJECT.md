# Limble Oracle — Company Knowledge & Product Intelligence

> **New agent? Start here.** Read this entire file before doing anything. All credentials, API keys, architecture decisions, and session context are here. You should not need to ask the user for anything that is already documented below.

---

## What This Is

A Custom GPT ("Limble Oracle") that serves as a company knowledge and product intelligence agent for Ken Kyle (ken.kyle@limblecmms.com).

Architecture: Custom GPT with GPT Actions → n8n webhooks → third-party services + keyword search knowledge base → structured JSON response → GPT synthesizes into natural language for the user.

**GPT type:** Custom GPT (not a Project, not Custom Instructions — those don't support GPT Actions).

**Sister project:** [myAgent](/Users/limble/Documents/MyAgent) — Ken's personal work secretary. Handles Gmail, Google Calendar, personal Jira tickets, personal Slack mentions/DMs, Salesforce, and Gong. If a question is about "what do I (Ken) need to do right now," it belongs in myAgent. If it's about "how does Limble work / what changed / what does the API say," it belongs here.

---

## Scope — What Belongs Here vs. myAgent

| Domain | Limble Oracle | myAgent |
|---|---|---|
| API documentation | Lookup, search, explain endpoints (apidocs.limblecmms.com) | — |
| Help articles | Search, reference (help.limblecmms.com) | — |
| Security docs | Search, reference (trust.limblecmms.com) | — |
| Confluence | Page search, space browsing, product specs | — |
| Slack | Product channels, engineering updates (future — blocked) | Ken's @mentions, DMs |
| Weekly digest email | Autonomous scheduled email summarizing changes | — |
| Gmail | Sends digest emails | Ken's inbox, read/unread |
| Google Calendar | — | Ken's schedule, create events |
| Salesforce | — | Ken's accounts, opportunities |
| Gong | — | Ken's call history |

---

## Session Plan — Where We Are

| Milestone | Goal | Status |
|---|---|---|
| 1 | Foundation — n8n webhook + Custom GPT shell | **Complete** |
| 2 | Confluence integration | **Complete** |
| 3 | Knowledge Base — API docs, help articles, security docs | **Complete** — infrastructure + API docs (186 endpoints) + help articles (184 articles) + security docs (8 documents) seeded (378 total), end-to-end tested, weekly auto-refresh + manual GPT trigger live |
| 4 | Slack product channel monitoring | Future Enhancement |
| 5 | Weekly digest email | Future Enhancement |

**To start a session:** find its entry in the Session Detail section below, read the goal and steps, then execute.

---

## Architecture (Custom GPT + n8n — same proven pattern as myAgent)

### ChatGPT Custom GPT side
- One GPT Action with a single webhook endpoint
- JSON schema with an `operation` field (enum) that routes to different sub-workflows
- All parameters passed in POST body as flat JSON
- GPT instructions: call the webhook immediately, never fabricate a response — always wait for actual n8n data before replying

### n8n side
- One webhook node receives all GPT requests
- A Switch node routes on the `operation` field
- Each operation executes and returns structured JSON
- GPT receives JSON and synthesizes into natural language
- Separate scheduled workflows run autonomously (weekly digest, doc refresh)

### Knowledge base pipeline
- Scheduled n8n workflow scrapes API docs, help articles, and security docs on a weekly cron
- Documents are chunked at logical boundaries and stored as text + metadata in the main workflow's `staticData` (via n8n API)
- At query time, the `search_knowledge_base` operation uses TF-IDF keyword search to find relevant chunks
- ChatGPT handles semantic understanding on both ends: interpreting the user's question into precise search terms, then synthesizing results into natural language
- No external vector DB or embedding API needed — all search logic runs in n8n Code nodes

### Key principles
- Instructions field = behavior logic only
- Knowledge file = reference data, schemas, templates
- Keep GPT instructions lean
- No filler phrases — direct, fast responses (internal power user, not an onboarding customer)
- Never send raw unfiltered data to GPT — summarize/filter at the n8n layer first

---

## Service Status

| Service | Status | Notes |
|---|---|---|
| Confluence | ✅ Connected | Ken Kyle, domain: limble.atlassian.net. Connectivity confirmed in myAgent Session 1. |
| API Docs | ✅ Confirmed | `https://apidocs.limblecmms.com` — primary source of truth, changes frequently. Public scrape. |
| Help Articles | ✅ Confirmed | `https://help.limblecmms.com/en/` — secondary context source. Public scrape (Intercom-powered). |
| Security Docs | ✅ Confirmed | `https://trust.limblecmms.com` — Drata Trust Center. Public scrape. |
| Gmail | ✅ Connected | ken.kyle@limblecmms.com. Used here only for sending weekly digest emails. |
| Slack | ⏳ Future Enhancement | App created (myAgent), pending workspace admin approval. |
| Knowledge Base | ✅ Infrastructure ready, all 3 sources loaded | TF-IDF keyword search in n8n Code nodes. Documents stored in workflow `staticData` via n8n API. 186 API doc endpoints + 184 help articles + 9 security docs seeded (379 total). No external vector DB — no additional cost or service accounts. |

---

## All Credentials

### n8n API (shared with myAgent — same instance)
- **Instance URL:** `https://limble.app.n8n.cloud`
- **Project ID:** `VCvfphzAIfW1YtjO`
- **Project URL:** `https://limble.app.n8n.cloud/projects/VCvfphzAIfW1YtjO/workflows`
- **API Key:** See `N8N_API_KEY` in `.env`
- **API Base URL:** `https://limble.app.n8n.cloud/api/v1`

### Atlassian (Jira + Confluence) — shared with myAgent
- **Domain:** `limble` (full: limble.atlassian.net)
- **Email:** `ken.kyle@limblecmms.com`
- **API Token:** See `ATLASSIAN_API_TOKEN` in `.env`
- **Auth header:** `Basic ` + base64(`ken.kyle@limblecmms.com:TOKEN`)
- **Token expires:** Mar 2, 2027 (1 year)

### Gmail (for weekly digest sending) — shared with myAgent
- **Account:** `ken.kyle@limblecmms.com`
- **Scopes:** `gmail.modify` (read + mark read/unread), `calendar.readonly`, `calendar.events`
- **GCP Project:** `limble-location-creator`
- **GCP OAuth Client ID:** See `GCP_OAUTH_CLIENT_ID` in `.env`
- **GCP OAuth Client Secret:** See `GCP_OAUTH_CLIENT_SECRET` in `.env`
- **n8n credential:** `myAgent — Google OAuth2` (type: `googleOAuth2Api`, ID: `4ImyZdi42UyocVQu`) — auto-refreshes, no manual token management needed
- **Redirect URIs registered in GCP:** `https://limble.app.n8n.cloud/rest/oauth2-credential/callback` and `https://oauth.n8n.cloud/oauth2/callback`

### Slack — shared with myAgent
- **App name:** `myAgent`
- **App ID:** `A0AHM0EUA07`
- **Client ID:** See `SLACK_CLIENT_ID` in `.env`
- **Client Secret:** See `SLACK_CLIENT_SECRET` in `.env`
- **Signing Secret:** See `SLACK_SIGNING_SECRET` in `.env`
- **Bot Token:** NOT YET — issued after workspace admin approves app installation
- **Scopes configured:** `channels:read`, `users:read`, `chat:write`
- **Next step:** When admin approves → api.slack.com/apps → myAgent → OAuth & Permissions → Install to Workspace → copy xoxb- token → add here

### Postman API (for API docs collection)
- **Account:** ken.kyle@limble.com (free plan)
- **API Key:** See `POSTMAN_API_KEY` in `.env`
- **Collection UID:** See `POSTMAN_COLLECTION_UID` in `.env`
- **Collection:** Limble API V2 (forked from limbleapiqa public workspace)
- **Original collection:** `5190375-ad21a7d0-42d7-4a14-991b-f2e9d2a709a8`
- **Usage:** Scraper script fetches collection JSON via `GET https://api.getpostman.com/collections/{uid}` to extract endpoint documentation

### Knowledge Base Storage
- **Provider:** n8n workflow `staticData` (no external service)
- **Architecture:** Documents stored as text + metadata in the main webhook workflow's `staticData` field, read/written via n8n API from Code nodes
- **Search:** TF-IDF keyword search computed in Code nodes — no embeddings or external AI APIs needed
- **Content hashing:** cyrb53 hash per document for weekly change detection
- **Why not a vector DB:** Org policy prohibits creating accounts for external services. Keyword search works well for technical documentation because users and ChatGPT use precise terminology. ChatGPT acts as the semantic layer — it translates natural language queries into good search terms and synthesizes results.
- **Constraint:** `this.getWorkflowStaticData('global')` is NOT available in n8n Code node v2. Instead, Code nodes read/write staticData via the n8n REST API (`GET/PUT /api/v1/workflows/{id}`).

### OpenAI API
- **API Key:** See `OPENAI_API_KEY` in `.env`
- **Status:** Key created but **billing not enabled** — cannot make API calls. Kept for future use if billing is approved.
- **Note:** Not currently used. Knowledge base uses keyword search instead of embeddings.

### API Documentation Source
- **URL:** `https://apidocs.limblecmms.com`
- **Format:** HTML docs site (public, scrapeable)
- **Role:** Primary source of truth for all API questions. Changes frequently.

### Help Articles Source
- **URL:** `https://help.limblecmms.com/en/`
- **Platform:** Intercom Help Center
- **Role:** Secondary context — functional explanations, use cases, workflows. Does not override API docs.

### Security Docs Source
- **URL:** `https://trust.limblecmms.com`
- **Platform:** Drata Trust Center
- **Role:** Security posture, compliance, certifications. Public pages only.

---

## n8n Workflows

| ID | Name | URL | Status |
|---|---|---|---|
| V2adW0EuNIIDwr1i | Limble Oracle — Main Webhook | [Open in n8n](https://limble.app.n8n.cloud/workflow/V2adW0EuNIIDwr1i) | **Active** — Webhook: `https://limble.app.n8n.cloud/webhook/limble-oracle` |
| 4LOYUPqO4hlHrPDm | Limble Oracle — Doc Refresh | [Open in n8n](https://limble.app.n8n.cloud/workflow/4LOYUPqO4hlHrPDm) | **Active** — Schedule: Sunday 10:00 UTC (3:00 AM MST / 4:00 AM MDT). Webhook: `https://limble.app.n8n.cloud/webhook/doc-refresh` |
| ZJGBHkpP8tuLRh9f | Limble Oracle — Analytics | [Open in n8n](https://limble.app.n8n.cloud/workflow/ZJGBHkpP8tuLRh9f) | **Active** — Webhook: `https://limble.app.n8n.cloud/webhook/limble-oracle-analytics` |
| TBD | Limble Oracle — Weekly Digest (weekly cron) | — | To be created (Session 6) |

---

## n8n API Cookbook (lessons learned — inherited from myAgent)

### Auth header
```
X-N8N-API-KEY: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Create workflow (POST)
```bash
curl -X POST "https://limble.app.n8n.cloud/api/v1/workflows" \
  -H "X-N8N-API-KEY: KEY" \
  -H "Content-Type: application/json" \
  -d '{"name":"...","nodes":[...],"connections":{...},"settings":{"executionOrder":"v1"},"staticData":null}'
```
- No `projectId` query param — workflow automatically lands in the user's default project (which is the right one)
- Returns `{"id": "...", "name": "..."}` on success

### Update workflow (PUT)
```bash
curl -X PUT "https://limble.app.n8n.cloud/api/v1/workflows/WORKFLOW_ID" \
  -H "X-N8N-API-KEY: KEY" \
  -H "Content-Type: application/json" \
  -d @payload.json
```
- **CRITICAL: Always fetch the live workflow first, then modify, then PUT back** — never reconstruct from scratch or you'll wipe credentials the user entered
- **Only include these fields in the PUT body:** `name`, `nodes`, `connections`, `settings`, `staticData` — any other fields cause a 400 error
- Use Python to build the payload (avoids JSON escaping issues with large JS code blocks), write to a temp file, then `curl -d @file`

### Fetch workflow
```bash
curl "https://limble.app.n8n.cloud/api/v1/workflows/WORKFLOW_ID" -H "X-N8N-API-KEY: KEY"
```

### Trigger execution
- **Not supported via API for manual-trigger workflows** — user must click "Execute workflow" in the n8n UI
- Workaround: convert to webhook trigger if API triggering is needed

### Code node requirements
- `fetch` is NOT available — use `this.helpers.httpRequest()` instead
- Pattern for GET:
```javascript
const r = await this.helpers.httpRequest({
  method: 'GET',
  url: 'https://...',
  headers: { 'Authorization': 'Bearer TOKEN' },
  returnFullResponse: true,
  ignoreHttpStatusErrors: true
});
const body = typeof r.body === 'string' ? JSON.parse(r.body) : r.body;
```
- Pattern for POST with form data:
```javascript
const r = await this.helpers.httpRequest({
  method: 'POST',
  url: 'https://...',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  body: 'key=value&key2=value2',
  returnFullResponse: true,
  ignoreHttpStatusErrors: true
});
```
- `Buffer` is available for base64 encoding
- `encodeURIComponent` is available

### Credential IDs — how to get them (API is locked)
- `GET /api/v1/credentials` returns **Forbidden** — credential listing is blocked by n8n regardless of API key scope
- To wire a credential to a node via API PUT, you need the credential ID
- **How to get it:** n8n UI → Credentials tab → click the credential → copy the ID from the browser URL: `https://limble.app.n8n.cloud/credentials/CREDENTIAL_ID/edit`
- Once you have the ID, set it in the node JSON like:
```json
"credentials": {
  "googleOAuth2Api": { "id": "CREDENTIAL_ID", "name": "myAgent — Google OAuth2" }
}
```
- `predefinedCredentialType` + `nodeCredentialType` on HTTP Request nodes does NOT auto-select the credential at runtime — explicit ID is required
- **Do not ask the user to wire credentials manually in the UI** — get the ID and do it via API PUT

### Credential registry (update here when credentials are added to n8n)
| Name | Type | n8n Credential ID |
|---|---|---|
| myAgent — Google OAuth2 | googleOAuth2Api | `4ImyZdi42UyocVQu` |

### Atlassian auth pattern (no n8n credential needed)
- Auth is hardcoded directly in Code nodes using `this.helpers.httpRequest()` with a Basic auth header
- Token sourced from myAgent Connectivity Test workflow (ID: `X1fae7wurRQmUkUB`)
- Pattern: `Buffer.from('email:token').toString('base64')` → `Authorization: Basic <encoded>`
- This avoids needing n8n Variables or n8n Credentials for Atlassian

### Code node staticData access (CRITICAL)
- `this.getWorkflowStaticData('global')` is **NOT available** in Code node v2 — it throws `this.getWorkflowStaticData is not a function`
- To read/write workflow staticData from a Code node, use the n8n REST API via `this.helpers.httpRequest()`:
```javascript
// READ: fetch workflow, parse staticData
const wfResp = await this.helpers.httpRequest({
  method: 'GET',
  url: 'https://limble.app.n8n.cloud/api/v1/workflows/WORKFLOW_ID',
  headers: { 'X-N8N-API-KEY': N8N_KEY },
  returnFullResponse: true, ignoreHttpStatusErrors: true
});
const wf = typeof wfResp.body === 'string' ? JSON.parse(wfResp.body) : wfResp.body;
const staticData = typeof wf.staticData === 'string' ? JSON.parse(wf.staticData) : (wf.staticData || {});

// WRITE: modify staticData, PUT back
staticData.myKey = myValue;
const putPayload = { name: wf.name, nodes: wf.nodes, connections: wf.connections, settings: wf.settings, staticData: staticData };
await this.helpers.httpRequest({
  method: 'PUT', url: '...same URL...',
  headers: { 'X-N8N-API-KEY': N8N_KEY, 'Content-Type': 'application/json' },
  body: JSON.stringify(putPayload),
  returnFullResponse: true, ignoreHttpStatusErrors: true
});
```
- N8N_API_KEY must be hardcoded in the Code node (same pattern as Atlassian auth)

### Python helper pattern for building and pushing workflow updates
```python
import json, subprocess

# 1. Fetch live workflow
# curl -s GET ... > /tmp/current_workflow.json

# 2. Load, modify, strip to allowed fields only
with open('/tmp/current_workflow.json') as f:
    workflow = json.load(f)

payload = {k: workflow[k] for k in ['name','nodes','connections','settings','staticData'] if k in workflow}

# 3. Make your changes to payload['nodes']

# 4. Write and PUT
with open('/tmp/payload.json', 'w') as f:
    json.dump(payload, f)
# curl -X PUT ... -d @/tmp/payload.json
```

---

## Session Detail

> Full step-by-step breakdown is in [BUILD_PLAN.md](BUILD_PLAN.md). Below is a summary for quick reference.

### Milestone 1 — Foundation (n8n Webhook + Custom GPT Shell) — COMPLETE

**Goal:** Create the n8n webhook workflow and Custom GPT shell. Steps 1.1–1.12 in BUILD_PLAN.md.

**Completed:**
- n8n workflow created and activated (ID: `V2adW0EuNIIDwr1i`)
- Webhook URL: `https://limble.app.n8n.cloud/webhook/limble-oracle`
- Nodes: Webhook → Parse & Validate → Route Operation (Switch) → Ping Handler / Error / Unknown → Respond to Webhook
- OpenAPI schema: `openapi-schema.yaml`
- GPT instructions: `gpt-instructions.md`
- Custom GPT "Limble Oracle" created in ChatGPT with GPT Action wired to webhook
- End-to-end ping test: confirmed working

**Operations defined in schema:**
- `ping` — echo test for round-trip validation
- `search_knowledge_base` — unified semantic search across API docs, help articles, security docs
- `search_confluence` — search Confluence by keyword
- `get_confluence_page` — retrieve full Confluence page by ID or title
- `refresh_knowledge_base` — manual trigger to re-scrape and re-embed knowledge sources
- `get_refresh_status` — return last refresh status
- `get_usage_stats` — usage analytics (sessions, questions per session, trends)

---

### Milestone 2 — Confluence Integration — COMPLETE

**Goal:** Build `search_confluence` and `get_confluence_page` operations.

**Completed:**
- Two new branches added to Route Operation switch: `search_confluence`, `get_confluence_page`
- **Search Confluence** Code node: CQL text search via `/wiki/rest/api/search`, returns titles, excerpts, URLs, page IDs, space names. Post-filters archived pages in JS (`content.status === 'archived'`). Note: `/wiki/rest/api/search` does not support `status` in CQL — filtering is client-side. Overfetches by 20 to compensate.
- **Get Confluence Page** Code node: fetch by page ID or title via `/wiki/rest/api/content`, strips Confluence storage format HTML to clean readable text, truncates at 4000 chars. Returns error if page is archived (`page.status === 'archived'`).
- Auth: Basic auth with Atlassian API token (hardcoded in Code nodes, same pattern as myAgent Connectivity Test)
- Atlassian token stored in `.env` as `ATLASSIAN_API_TOKEN`
- All tests passing: search returns results, get page by ID works, get page by title works
- HTML entity decoding handles smart quotes, em/en dashes, ellipsis, and standard entities

---

### Milestone 3 — Knowledge Base

**Goal:** Build unified knowledge base with keyword search, weekly auto-refresh, and change detection.

**Sources (all confirmed):**
- API docs: `https://apidocs.limblecmms.com` (primary source of truth)
- Help articles: `https://help.limblecmms.com/en/` (secondary context)
- Security docs: `https://trust.limblecmms.com` (Drata Trust Center)

**Step 3.1 — Infrastructure — COMPLETE**

Architecture decision: No external vector DB or embedding API. Uses TF-IDF keyword search in n8n Code nodes with documents stored in workflow `staticData` via the n8n REST API.

Completed:
- `search_knowledge_base` branch added to Route Operation switch — Code node performs TF-IDF keyword search with optional `source` filter, reads KB from workflow staticData via n8n API
- `seed_knowledge_base` branch added — Code node accepts document array, computes content hashes, stores in workflow staticData via n8n API (reusable template for 3.2–3.4 scrapers)
- Respond nodes wired for both branches
- Round-trip tested: seeded 5 test documents (2 api_docs, 1 help_articles, 2 security_docs), verified search returns correct results with source filtering
- All existing operations (ping, search_confluence, get_confluence_page) confirmed still working

Key implementation details:
- `this.getWorkflowStaticData('global')` is NOT available in Code node v2 — storage uses n8n REST API instead
- N8N_API_KEY hardcoded in Code nodes (same pattern as Atlassian auth)
- Content hash uses cyrb53 (53-bit JS hash) for change detection
- staticData schema: `{ kb: { documents: [{id, text, source, url, title, content_hash}], last_refresh, stats } }`

**Step 3.2 — API Documentation Scraper — COMPLETE**

Crawl strategy: API docs site (`apidocs.limblecmms.com`) is a Postman-published JS SPA — cannot be scraped via HTTP. Instead, fetches the Limble API V2 Postman collection JSON via the Postman API (free account, forked collection).

Completed:
- Python scraper script: `scripts/seed_api_docs.py` — fetches collection via Postman API, walks folder/request tree, strips HTML descriptions, formats clean text per endpoint
- 186 endpoint documents extracted and seeded into KB (one doc per endpoint)
- Each doc includes: method, URL path, category breadcrumb, description (HTML stripped), parameters, request body example, response example
- Postman API key and collection UID stored in `.env`
- Updated `seed_knowledge_base` n8n Code node to merge by source — new documents for a source replace only that source's docs, preserving other sources
- Search verified: "POST asset create new" → `POST /v2/assets`, "webhook endpoints" → all 4 webhook CRUD endpoints, "purchase" → PO endpoints

**Step 3.3 — Help Articles Scraper — COMPLETE**

Crawl strategy: Help center (`help.limblecmms.com`) is an Intercom-powered Next.js SSR site. Homepage `__NEXT_DATA__` JSON contains all 12 collection URLs. Collection pages render article links in HTML (server-side), including subcollection links for nested categories.

Completed:
- Python scraper script: `scripts/seed_help_articles.py` — crawls homepage for collections, crawls collection + subcollection pages for article URLs, fetches each article page, extracts `<article>` tag content, strips HTML to clean text
- 184 help articles extracted and seeded into KB (one doc per article)
- Each doc includes: article title, full cleaned body text, source URL
- Rate limiting: 1-second delay between requests (per robots.txt `Crawl-delay: 1`)
- No new dependencies or credentials needed — public site, all stdlib Python
- Search verified: "preventive maintenance" → relevant PM articles, "work request portal" → portal setup guides, "QR codes printing" → QR label articles

**Step 3.4 — Security Docs Seeder — COMPLETE**

Approach: Drata trust center (`trust.limblecmms.com`) is a JavaScript SPA that cannot be scraped with curl. Content is small and relatively static, so it is pre-structured in the seeder script rather than crawled.

Completed:
- Python seeder script: `scripts/seed_security_docs.py` — pre-structured trust center content (compliance, monitoring controls, subprocessors), seeds via webhook
- 8 security docs seeded into KB (one doc per section: compliance/certifications, 6 control categories, subprocessors)
- Each doc includes: section title, full text content, source URL
- No new dependencies or credentials needed — pure stdlib Python + curl
- Search verified: "SOC 2" → compliance doc, "subprocessors" → subprocessors doc, "encryption" → data/infra/product security docs, "penetration test" → app security doc

**Step 3.5 — End-to-End GPT Testing — COMPLETE**

Completed:
- OpenAPI schema verified: all request params (`query`, `source`, `max_results`) and response fields (`title`, `content`, `source`, `url`, `score`) match the n8n Code node implementation
- Schema descriptions clarified: `excerpt` and `last_updated` marked as Confluence-only fields
- Unknown Operation handler updated to list all supported operations (was missing `search_knowledge_base` and `seed_knowledge_base`)
- 4 webhook curl tests passed: API docs, security docs, help articles, cross-source — all return correct results with proper source filtering
- `refresh_knowledge_base` correctly falls through to Unknown Operation handler with clear error (implementation pending in 3.6)

**Step 3.6 — Weekly Refresh + Manual Trigger — COMPLETE**

Completed:
- Doc Refresh workflow created (ID: `4LOYUPqO4hlHrPDm`), activated with Schedule Trigger (Sunday 07:00 UTC) and Webhook Trigger
- 3 Code nodes: Scrape API Docs (Postman API fetch), Scrape Help Articles (index-page discovery + new-article-only crawl), Compare & Update KB (content hash comparison, selective update, change logging)
- `refresh_knowledge_base` operation added to main webhook — calls Doc Refresh webhook, responds immediately to GPT with confirmation
- Change detection works: per-source hash comparison, only updates sources with actual content changes, logs results to `kb.last_refresh_log` in staticData
- n8n Cloud 60s execution timeout handled by optimizing help articles crawl (index pages only, ~15 requests, new articles fetched on demand vs. full re-crawl)
- Tested: manual trigger via main webhook, direct webhook trigger, both succeed in ~17 seconds. All existing operations (ping, search_knowledge_base, search_confluence, get_confluence_page) confirmed unaffected

**Milestone 3 — COMPLETE**

**Hardening pass (2026-03-05) — 10 improvements applied (no new services):**
- `seed_api_docs.py`: BATCH_SIZE (50) was introduced — later discovered to be a bug (see Bug fix pass below; fixed to 500).
- `seed_security_docs.py`: `SECURITY_DOCS_LAST_REVIEWED` hardcoded to a real date string; no longer stamps today's date on every run.
- All 3 seeder scripts: now pass `"secret": "lim-seed-8f3a2b91"` in the `seed_knowledge_base` payload.
- **Parse & Validate n8n node**: added required-parameter validation (`query` required for search ops, `page_id`/`page_title` required for `get_confluence_page`) and a secret guard on `seed_knowledge_base` — unauthorized callers get a clean error instead of routing through.
- **Search Confluence node**: when all results are archived (empty after filter), returns a descriptive message instead of silently returning 0 results.
- **Search Knowledge Base node**: `content` field truncated at 1,500 chars per result to keep GPT response payloads manageable.
- **New `get_refresh_status` operation**: reads `kb.last_refresh_log` from staticData and returns per-source status, counts, and timestamps. Added to OpenAPI schema (v1.2.0), Switch node, Code node, and Respond node in main workflow.
- **Compare & Update KB (Doc Refresh)**: `last_updated` field now preserved in `processedDocs` on update; `completed_at` added to refresh log; inline security docs updated to include `last_updated: "2026-03-05"`.
- **GPT instructions**: added help-article date accuracy caveat (dates reflect initial crawl, not live Intercom updates); added cross-source dual-call rule for feature+API questions; added `get_refresh_status` usage.

**Hardening pass 2 (2026-03-05) — 9 code-quality improvements (no new services):**
- Created shared `scripts/utils.py` — `curl_post`, `curl_get_text`, `load_env`/`require_env`, `html_to_text`, and `seed_documents` extracted from duplicated code across all 3 seeder scripts.
- All 3 seeder scripts refactored to import from `utils.py` — eliminated ~200 lines of duplicated code.
- `seed_help_articles.py` now uses `seed_documents()` — batch_size later fixed to 500 (see Bug fix pass below).
- `SEED_SECRET` and `WEBHOOK_URL` moved from hardcoded constants (3 files) to `.env` — single source of truth, loaded via `require_env()`.
- `.gitignore` updated to exclude `__pycache__/` and `*.pyc`.
- `curl_post` now uses `tempfile.NamedTemporaryFile` instead of hardcoded `/tmp/` paths — eliminates race conditions.
- Fixed no-op list comprehension in `seed_api_docs.py` — query params now properly grouped (enabled first, disabled second).
- Added "Zero results — retry before giving up" section to `gpt-instructions.md` — GPT now rephrases queries and tries without source filters before reporting nothing found.
- Added robust JSON parsing (`_parse_json_response`) — prints response preview on non-JSON errors instead of crashing with an unhelpful `JSONDecodeError`.

**Post-M3 additions (2026-03-05) — `last_updated` + conflict detection:**
- All 3 scraper scripts now emit `last_updated` per document: `seed_api_docs.py` uses `item.updatedAt` from Postman; `seed_help_articles.py` parses Intercom's relative date string (`articleContent.lastUpdated`) from `__NEXT_DATA__` into an approximate ISO date; `seed_security_docs.py` hardcodes today's date as the review date.
- `seed_knowledge_base` n8n node: stores `last_updated` field alongside existing schema fields.
- `search_knowledge_base` n8n node: returns `last_updated` in each result (empty string if unavailable).
- Doc Refresh workflow: `Scrape API Docs` and `Scrape Help Articles` nodes updated to capture and pass `last_updated` for new articles.
- GPT instructions: new "Conflicting information" section — calls out conflicts explicitly, lists all sources, defers to most recently updated; falls back to source hierarchy if dates unavailable or tied.
- `openapi-schema.yaml`: `last_updated` field description updated to reflect availability for all sources.

**Bug fix pass (2026-03-05) — 4 critical fixes from SE simulation testing:**
- Fixed batch_size bug in `scripts/utils.py`: `seed_knowledge_base` n8n operation replaces all docs for a source per call, so `batch_size=50` was overwriting previous batches (only last batch survived). Changed default from 50 to 500 so all docs go in one call.
- Re-seeded API docs: all 186 endpoints were missing from KB. Re-seeded in single batch — confirmed 186 docs stored.
- Enriched security docs (`scripts/seed_security_docs.py`): expanded from bullet-point control names to substantive paragraphs covering SOC 2 Type II (annual audit, NDA report), GDPR (DSARs, DPA), encryption (AES-256, TLS 1.2+), data residency (AWS regions), DR/BCP, incident response, auth/SSO, and subprocessors. 8 docs → 9 docs.
- Updated Doc Refresh schedule from Sunday 07:00 UTC (midnight MT) to **Sunday 10:00 UTC (3:00 AM MST / 4:00 AM MDT)**.
- KB state after fixes: 379 total documents (186 api_docs + 184 help_articles + 9 security_docs).

**Response payload optimization (2026-03-05) — fixed "Error in message stream" in ChatGPT:**
- **Root cause:** Complex questions caused ChatGPT to make 3-4 sequential action calls. Combined response payloads (~37KB) plus whitespace-heavy content from HTML-to-text conversion overwhelmed ChatGPT's response generation, causing "Something went wrong" and "Error in message stream" errors. n8n webhook itself returned 200 OK for all calls — failure was ChatGPT-side.
- **Fix 1:** Reduced `MAX_CONTENT_LENGTH` in Search Knowledge Base node from 1500 → 1000 chars per result.
- **Fix 2:** Added whitespace cleanup before truncation — collapses consecutive spaces/tabs, reduces excessive newlines (`(\n\s*){3,}` → `\n\n`), trims leading whitespace from lines. Whitespace waste dropped from 12-18% to 2-6%.
- **Result:** Per-call response size dropped from ~9.2KB to ~6.3KB (31% smaller). ChatGPT now completes multi-call questions without stream errors.

---

### Enhancement — Usage Analytics (2026-03-05)

**Goal:** Track usage to demonstrate adoption to leadership. Log sessions and questions per session, expose via `get_usage_stats` operation.

**Architecture:**
- Dedicated analytics workflow (`Limble Oracle — Analytics`, ID: `ZJGBHkpP8tuLRh9f`) with its own `staticData` — avoids fetching the full KB (~379 docs) on every analytics write.
- Main webhook's Parse & Validate node fires an HTTP POST to the analytics webhook on every non-meta operation, extracting `openai-conversation-id` and `openai-ephemeral-user-id` from ChatGPT request headers.
- Analytics webhook has two operations: `log_event` (append event, prune >90 days) and `get_stats` (compute metrics for a given period).
- Main webhook exposes `get_usage_stats` operation that proxies to the analytics webhook.

**Event schema** (stored in analytics workflow `staticData.events[]`):
- `ts` — ISO 8601 timestamp
- `cid` — conversation ID (session grouping)
- `uid` — ephemeral user ID (anonymized unique user counts)
- `op` — operation name
- `src` — source filter (for KB searches)

**Metrics returned by `get_usage_stats`** (with optional `period` parameter: `today`, `this_week`, `this_month`, `this_year`, `all`):
- Total sessions (unique conversation IDs)
- Total questions (webhook calls)
- Average questions per session
- Unique users
- Average session duration (minutes)
- Operation breakdown (count per operation type)
- Source breakdown (count per KB source filter)
- Busiest day of week
- Trend (current vs previous period comparison)

**Completed:**
- Analytics workflow created and activated (ID: `ZJGBHkpP8tuLRh9f`, webhook: `https://limble.app.n8n.cloud/webhook/limble-oracle-analytics`)
- Main webhook updated: Parse & Validate logs events, `get_usage_stats` switch branch + Code node + Respond node added
- Unknown Operation handler updated to list `get_usage_stats`
- OpenAPI schema updated to v1.3.0: `get_usage_stats` operation, `period` parameter, response fields
- GPT instructions updated with `get_usage_stats` usage guidance
- Setup script: `scripts/setup_analytics.py`
- End-to-end tested: log_event, get_stats, get_usage_stats via main webhook all confirmed working
- Operations excluded from logging: `ping`, `get_usage_stats`, `seed_knowledge_base`
- 90-day rolling retention with auto-pruning on each write

---

### Milestone 4 — Slack Product Channel Monitoring

**Status:** Future Enhancement — requires workspace admin approval for the myAgent Slack app and a bot token (xoxb-).

---

### Milestone 5 — Weekly Digest Email

**Status:** Future Enhancement — autonomous weekly email summarizing changes across all Oracle data sources.

---

## Use Cases (reference)

1. **"How do I use the assets API?"** → `search_knowledge_base` with source filter `api_docs`
2. **"How does preventive maintenance work in Limble?"** → `search_knowledge_base` (searches help articles + API docs)
3. **"What does Limble's SOC 2 status look like?"** → `search_knowledge_base` with source filter `security_docs`
4. **"Find me the Confluence page about X"** → `search_confluence` by keyword
5. **"Refresh the knowledge base"** → `refresh_knowledge_base` manual trigger
6. **"How many times has Oracle been used this month?"** → `get_usage_stats` with period `this_month`
7. **Weekly digest email** → autonomous, no user prompt needed

---

## Things to Avoid

- Don't build full workflows before confirming connectivity — validate first
- Never send raw unfiltered data to GPT — summarize at n8n layer (volume overflows context)
- GPT must never fabricate data — always wait for actual n8n response
- n8n Code nodes: use `this.helpers.httpRequest()` — `fetch` is not available
- n8n Code nodes: `this.helpers.httpRequestWithAuthentication()` is **blocked in the sandbox** — do not use it. Use HTTP Request nodes with OAuth2 credentials instead
- n8n API PUT: fetch live workflow first, preserve existing credentials, send minimal fields only (`name`, `nodes`, `connections`, `settings`, `staticData`)
- Don't use Python's `urllib` for HTTPS on macOS — SSL cert verification fails. Use `curl` via `subprocess` or write JSON to file and `curl -d @file`
- Never ask the user to wire credentials manually in the n8n UI — get the credential ID from the browser URL and do it via API PUT
- Never ask the user to manually set anything in n8n that can be done via the API — always try the API first
- GCP OAuth client is set up permanently — do not ask about it or suggest regenerating tokens
- For knowledge base: chunk documents at logical boundaries (endpoint, section), not arbitrary character counts — better retrieval quality
- **No new external service accounts** — org policy. All infrastructure must use existing services (n8n, Atlassian, Google Workspace, ChatGPT). No Pinecone, Supabase, Qdrant, etc.
- **No additional billing** — OpenAI API key exists but has no billing enabled. Use keyword search (TF-IDF), not embeddings. ChatGPT (covered by existing subscription) handles semantic understanding
