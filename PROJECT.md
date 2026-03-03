# Limble Oracle — Company Knowledge & Product Intelligence

> **New agent? Start here.** Read this entire file before doing anything. All credentials, API keys, architecture decisions, and session context are here. You should not need to ask the user for anything that is already documented below.

---

## What This Is

A Custom GPT ("Limble Oracle") that serves as a company knowledge and product intelligence agent for Ken Kyle (ken.kyle@limblecmms.com).

Architecture: Custom GPT with GPT Actions → n8n webhooks → third-party services + vector DB → structured JSON response → GPT synthesizes into natural language for the user.

**GPT type:** Custom GPT (not a Project, not Custom Instructions — those don't support GPT Actions).

**Sister project:** [myAgent](/Users/limble/Documents/MyAgent) — Ken's personal work secretary. Handles Gmail, Google Calendar, personal Jira tickets, personal Slack mentions/DMs, Salesforce, and Gong. If a question is about "what do I (Ken) need to do right now," it belongs in myAgent. If it's about "how does Limble work / what changed / what does the API say," it belongs here.

---

## Scope — What Belongs Here vs. myAgent

| Domain | Limble Oracle | myAgent |
|---|---|---|
| API documentation | Lookup, search, explain endpoints | — |
| Confluence | Page search, space browsing, product specs | — |
| Jira | What shipped recently, release history, feature/epic queries | Ken's assigned tickets, Ken's sprint |
| Slack | Product channels, engineering updates, announcements | Ken's @mentions, DMs |
| Weekly digest email | Autonomous scheduled email summarizing changes | — |
| Gmail | Sends digest emails | Ken's inbox, read/unread |
| Google Calendar | — | Ken's schedule, create events |
| Salesforce | — | Ken's accounts, opportunities |
| Gong | — | Ken's call history |

---

## Session Plan — Where We Are

| Session | Goal | Status |
|---|---|---|
| 1 | Architecture setup — n8n webhook + Custom GPT shell | Pending |
| 2 | API Documentation RAG pipeline | Pending |
| 3 | Confluence integration | Pending |
| 4 | Jira product-level queries | Pending |
| 5 | Slack product channel monitoring | Blocked — admin approval pending |
| 6 | Weekly digest email | Pending |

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

### RAG pipeline (API docs)
- Scheduled n8n workflow fetches API documentation on a weekly cron
- Documents are chunked and embedded, then stored in a vector database
- At query time, the `lookup_api_docs` operation does semantic search against the vector DB
- Returns relevant doc sections in the n8n response — GPT gets actual content, not guesses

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
| Confluence | ✅ Connected | Ken Kyle, domain: limble.atlassian.net. Same credentials as Jira. Connectivity confirmed in myAgent Session 1. |
| Jira | ✅ Connected | Ken Kyle, domain: limble.atlassian.net. Same credentials. Used here for product-level queries (not personal tickets). |
| Gmail | ✅ Connected | ken.kyle@limblecmms.com. Used here only for sending weekly digest emails. |
| Slack | ⏳ Blocked | App created (myAgent), pending workspace admin approval. No bot token yet. Used here for product channel monitoring. |
| API Docs source | ⏳ TBD | Need to identify the URL or source for Limble API documentation (OpenAPI spec, docs site, etc.). |
| Vector DB | ⏳ TBD | Options: Pinecone (managed, mature), Supabase pgvector (free tier), Qdrant (open-source). Decision deferred. |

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

### Vector DB
- **Provider:** TBD — deferred decision
- **Options under consideration:**
  - **Pinecone** — managed service, most mature n8n integration, generous free tier
  - **Supabase pgvector** — PostgreSQL-based, free tier friendly, good if already using Supabase
  - **Qdrant** — open-source, self-hostable, strong n8n support
- **Credentials:** To be added once provider is selected

### API Documentation Source
- **URL:** TBD — need to identify where Limble API docs live (OpenAPI spec URL, developer portal, etc.)
- **Format:** TBD (OpenAPI/Swagger YAML/JSON, HTML docs site, markdown, etc.)

---

## n8n Workflows

| ID | Name | URL | Status |
|---|---|---|---|
| TBD | Limble Oracle — Main Webhook | — | To be created (Session 1) |
| TBD | Limble Oracle — Doc Refresh (weekly cron) | — | To be created (Session 2) |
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

### Session 1 — Architecture Setup

**Goal:** Create the n8n webhook workflow and Custom GPT shell for Limble Oracle. Same pattern as myAgent Session 2 + 2b.

**Steps:**
1. Create n8n workflow `Limble Oracle — Main Webhook` with: Webhook node → Parse + Validate (Code) → Route Operation (Switch) → Respond to Webhook
2. Activate workflow, record webhook URL here
3. Create Custom GPT "Limble Oracle" in ChatGPT
4. Create OpenAPI schema (`openapi-schema.yaml`) with initial operations
5. Wire GPT Action to the webhook
6. Test end-to-end with a simple echo/ping operation

**Operations to define in schema (initial):**
- `lookup_api_docs` — semantic search over API documentation
- `search_confluence` — search Confluence by keyword
- `get_recent_releases` — recently completed Jira tickets/releases
- `get_channel_summary` — recent messages from specified Slack channels

---

### Session 2 — API Documentation RAG Pipeline

**Goal:** Build the weekly doc refresh workflow and the `lookup_api_docs` query operation.

**Prerequisites:**
- Identify the Limble API documentation source URL/format
- Select and set up a vector DB provider (Pinecone, Supabase pgvector, or Qdrant)

**Steps:**
1. Create n8n workflow `Limble Oracle — Doc Refresh` with Schedule Trigger (weekly)
2. Fetch API docs from source (HTTP Request node)
3. Chunk the documentation into sections (Code node)
4. Generate embeddings (OpenAI Embeddings node or similar)
5. Upsert into vector DB (native n8n node for chosen provider)
6. Add `lookup_api_docs` operation to main webhook workflow:
   - Receive query from GPT
   - Generate query embedding
   - Search vector DB for top-k similar chunks
   - Return relevant doc sections in response
7. Test: ask GPT about a specific API endpoint and verify it returns accurate documentation

**Vector DB decision:** Deferred. Options:
- **Pinecone** — managed, most mature n8n integration, generous free tier
- **Supabase pgvector** — PostgreSQL-based, free tier friendly
- **Qdrant** — open-source, self-hostable, strong n8n support

---

### Session 3 — Confluence Integration

**Goal:** Build `search_confluence` and `get_confluence_page` operations.

**Operations to build:**
- `search_confluence` — search across Confluence spaces by keyword, return page titles + snippets
- `get_confluence_page` — retrieve full page content by title or page ID

**Notes:**
- Confluence API is already connected (confirmed in myAgent Session 1)
- Uses same Atlassian API token as Jira
- Confluence REST API: `https://limble.atlassian.net/wiki/rest/api/content`

---

### Session 4 — Jira Product-Level Queries

**Goal:** Build product-focused Jira operations (distinct from myAgent's personal ticket operations).

**Operations to build:**
- `get_recent_releases` — tickets completed in the last N days or in a specific release/version
- `get_epic_status` — all tickets under an epic, with status breakdown
- `get_feature_history` — search Jira by component, label, or text for feature-related tickets

**Notes:**
- Same Atlassian credentials as Confluence
- JQL queries will target project-level filters rather than `assignee = currentUser()`

---

### Session 5 — Slack Product Channel Monitoring (requires bot token first)

**Prerequisite:** Bot token (xoxb-) — only available after workspace admin approves myAgent app.

**Operations to build:**
- `get_channel_summary` — recent messages from specified product/engineering channels
- Summarize by theme/topic, not raw message dump

**Channels to monitor (identify with user):**
- Product announcements
- Engineering updates
- Release notes
- Other TBD

---

### Session 6 — Weekly Digest Email

**Goal:** Autonomous weekly email summarizing what changed across all Oracle data sources.

**Steps:**
1. Create n8n workflow `Limble Oracle — Weekly Digest` with Schedule Trigger (weekly, Monday 7 AM MT)
2. Aggregate data from all sources:
   - API doc changes (diff from previous week's fetch, if detectable)
   - Confluence pages recently updated
   - Jira tickets completed in the last 7 days
   - Slack product channel highlights
3. Format into a clean HTML email
4. Send via Gmail to Ken (and optionally a distribution list)

**Notes:**
- This workflow runs autonomously — not triggered by GPT
- Uses the same Gmail OAuth credential as myAgent
- Consider adding a `get_weekly_digest` operation to the main webhook so GPT can also retrieve the latest digest on demand

---

## Use Cases (reference)

1. **"How do I use the assets API?"** → `lookup_api_docs` with query about assets endpoint
2. **"What shipped this week?"** → `get_recent_releases` for last 7 days
3. **"Find me the Confluence page about X"** → `search_confluence` by keyword
4. **"What's the status of [epic]?"** → `get_epic_status` with epic key
5. **"What's happening in #product-updates?"** → `get_channel_summary` for that channel
6. **Weekly digest email** → autonomous, no user prompt needed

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
- For API docs RAG: chunk documents at logical boundaries (endpoint, section), not arbitrary character counts — better retrieval quality
