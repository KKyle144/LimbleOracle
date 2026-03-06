#!/usr/bin/env python3
"""
Create the Limble Oracle Analytics workflow and wire it into the main webhook.

Usage: python3 scripts/setup_analytics.py

Creates a dedicated analytics workflow for lightweight usage tracking,
then updates the main webhook to log events and expose get_usage_stats.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from utils import require_env

env = require_env("N8N_API_KEY", "N8N_BASE_URL")
N8N_KEY = env["N8N_API_KEY"]
N8N_BASE = env["N8N_BASE_URL"].rstrip("/")
MAIN_WF_ID = "V2adW0EuNIIDwr1i"
ANALYTICS_WH_URL = "https://limble.app.n8n.cloud/webhook/limble-oracle-analytics"


def api(method, path, payload=None):
    """Call the n8n REST API."""
    url = f"{N8N_BASE}{path}"
    cmd = ["curl", "-s", "-X", method, url, "-H", f"X-N8N-API-KEY: {N8N_KEY}"]
    tmp_path = None
    if payload is not None:
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        json.dump(payload, tmp)
        tmp.close()
        tmp_path = Path(tmp.name)
        cmd += ["-H", "Content-Type: application/json", "-d", f"@{tmp_path}"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"curl error (exit {r.returncode}): {r.stderr}")
            sys.exit(1)
        return json.loads(r.stdout) if r.stdout.strip() else {}
    finally:
        if tmp_path:
            tmp_path.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# JavaScript code templates (use __PLACEHOLDER__ markers, replaced at runtime)
# ---------------------------------------------------------------------------

LOG_EVENT_JS = r"""
const raw = $input.first().json;
const body = raw.body || raw;

const N8N_KEY = '__N8N_KEY__';
const WORKFLOW_ID = '__WF_ID__';
const API_BASE = '__API_BASE__';

const wfResp = await this.helpers.httpRequest({
  method: 'GET',
  url: API_BASE + '/workflows/' + WORKFLOW_ID,
  headers: { 'X-N8N-API-KEY': N8N_KEY },
  returnFullResponse: true,
  ignoreHttpStatusErrors: true
});

const wf = typeof wfResp.body === 'string' ? JSON.parse(wfResp.body) : wfResp.body;
const sd = typeof wf.staticData === 'string'
  ? JSON.parse(wf.staticData)
  : (wf.staticData || {});

if (!sd.events) sd.events = [];

sd.events.push({
  ts: body.ts || new Date().toISOString(),
  cid: body.cid || null,
  uid: body.uid || null,
  op: body.op || 'unknown',
  src: body.src || null
});

// Prune events older than 90 days
const cutoff = new Date();
cutoff.setDate(cutoff.getDate() - 90);
const cutoffISO = cutoff.toISOString();
sd.events = sd.events.filter(e => e.ts >= cutoffISO);

await this.helpers.httpRequest({
  method: 'PUT',
  url: API_BASE + '/workflows/' + WORKFLOW_ID,
  headers: { 'X-N8N-API-KEY': N8N_KEY, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    name: wf.name, nodes: wf.nodes, connections: wf.connections,
    settings: wf.settings, staticData: sd
  }),
  returnFullResponse: true,
  ignoreHttpStatusErrors: true
});

return [{ json: {
  status: 'ok',
  message: 'Event logged',
  total_events: sd.events.length
} }];
""".strip()


GET_STATS_JS = r"""
const raw = $input.first().json;
const body = raw.body || raw;
const period = body.period || 'this_month';

const N8N_KEY = '__N8N_KEY__';
const WORKFLOW_ID = '__WF_ID__';
const API_BASE = '__API_BASE__';

const wfResp = await this.helpers.httpRequest({
  method: 'GET',
  url: API_BASE + '/workflows/' + WORKFLOW_ID,
  headers: { 'X-N8N-API-KEY': N8N_KEY },
  returnFullResponse: true,
  ignoreHttpStatusErrors: true
});

const wf = typeof wfResp.body === 'string' ? JSON.parse(wfResp.body) : wfResp.body;
const sd = typeof wf.staticData === 'string'
  ? JSON.parse(wf.staticData)
  : (wf.staticData || {});
const events = sd.events || [];

// ── Period bounds ──
const now = new Date();
let start, prevStart, prevEnd;

switch (period) {
  case 'today': {
    start = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    prevStart = new Date(start); prevStart.setDate(prevStart.getDate() - 1);
    prevEnd = new Date(start);
    break;
  }
  case 'this_week': {
    const dow = now.getDay();
    start = new Date(now.getFullYear(), now.getMonth(), now.getDate() - dow);
    prevStart = new Date(start); prevStart.setDate(prevStart.getDate() - 7);
    prevEnd = new Date(start);
    break;
  }
  case 'this_month': {
    start = new Date(now.getFullYear(), now.getMonth(), 1);
    prevStart = new Date(now.getFullYear(), now.getMonth() - 1, 1);
    prevEnd = new Date(start);
    break;
  }
  case 'this_year': {
    start = new Date(now.getFullYear(), 0, 1);
    prevStart = new Date(now.getFullYear() - 1, 0, 1);
    prevEnd = new Date(start);
    break;
  }
  case 'all': {
    start = new Date(0);
    prevStart = null;
    prevEnd = null;
    break;
  }
  default: {
    start = new Date(now.getFullYear(), now.getMonth(), 1);
    prevStart = new Date(now.getFullYear(), now.getMonth() - 1, 1);
    prevEnd = new Date(start);
  }
}

const startISO = start.toISOString();
const filtered = events.filter(e => e.ts >= startISO);

// ── Sessions ──
const sessionMap = {};
filtered.forEach(e => {
  if (e.cid) {
    if (!sessionMap[e.cid]) sessionMap[e.cid] = [];
    sessionMap[e.cid].push(e);
  }
});
const totalSessions = Object.keys(sessionMap).length;
const totalQuestions = filtered.length;
const avgPerSession = totalSessions > 0
  ? Math.round((totalQuestions / totalSessions) * 10) / 10
  : 0;

// ── Unique users ──
const uniqueUsers = new Set(filtered.map(e => e.uid).filter(Boolean)).size;

// ── Operation breakdown ──
const opBreakdown = {};
filtered.forEach(e => { opBreakdown[e.op] = (opBreakdown[e.op] || 0) + 1; });

// ── Source breakdown (KB searches only) ──
const srcBreakdown = {};
filtered.filter(e => e.src).forEach(e => {
  srcBreakdown[e.src] = (srcBreakdown[e.src] || 0) + 1;
});

// ── Busiest day of week ──
const dayNames = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
const dayCounts = [0,0,0,0,0,0,0];
filtered.forEach(e => { dayCounts[new Date(e.ts).getDay()]++; });
const maxDayCount = Math.max(...dayCounts);
const busiestDay = totalQuestions > 0
  ? dayNames[dayCounts.indexOf(maxDayCount)]
  : 'N/A';

// ── Avg session duration (minutes) ──
const durations = Object.values(sessionMap).map(evts => {
  if (evts.length < 2) return 0;
  const times = evts.map(e => new Date(e.ts).getTime()).sort((a,b) => a - b);
  return (times[times.length - 1] - times[0]) / 60000;
}).filter(d => d > 0);
const avgSessionMin = durations.length > 0
  ? Math.round(durations.reduce((a,b) => a + b, 0) / durations.length * 10) / 10
  : 0;

// ── Trend (current vs previous period) ──
let trend = null;
if (prevStart && prevEnd) {
  const ps = prevStart.toISOString();
  const pe = prevEnd.toISOString();
  const prev = events.filter(e => e.ts >= ps && e.ts < pe);
  const prevSessions = new Set(prev.map(e => e.cid).filter(Boolean)).size;
  trend = {
    previous_period_sessions: prevSessions,
    previous_period_questions: prev.length,
    session_change: totalSessions - prevSessions,
    question_change: totalQuestions - prev.length
  };
}

return [{ json: {
  status: 'ok',
  period,
  total_sessions: totalSessions,
  total_questions: totalQuestions,
  avg_questions_per_session: avgPerSession,
  unique_users: uniqueUsers,
  avg_session_duration_minutes: avgSessionMin,
  operation_breakdown: opBreakdown,
  source_breakdown: srcBreakdown,
  busiest_day: busiestDay,
  trend,
  data_retention_days: 90,
  events_in_store: events.length
} }];
""".strip()


def inject(template, wf_id):
    """Replace placeholders in JS templates with actual values."""
    return (
        template
        .replace("__N8N_KEY__", N8N_KEY)
        .replace("__WF_ID__", wf_id)
        .replace("__API_BASE__", N8N_BASE)
    )


# ═══════════════════════════════════════════════════════════════
# STEP 1 — Create analytics workflow (placeholder code)
# ═══════════════════════════════════════════════════════════════

PLACEHOLDER_JS = "return [{ json: { status: 'placeholder' } }];"

analytics_wf = {
    "name": "Limble Oracle \u2014 Analytics",
    "nodes": [
        {
            "id": "analytics-wh",
            "name": "Webhook",
            "type": "n8n-nodes-base.webhook",
            "typeVersion": 2,
            "position": [0, 0],
            "webhookId": "limble-oracle-analytics",
            "parameters": {
                "httpMethod": "POST",
                "path": "limble-oracle-analytics",
                "responseMode": "responseNode",
                "options": {},
            },
        },
        {
            "id": "analytics-switch",
            "name": "Route Analytics",
            "type": "n8n-nodes-base.switch",
            "typeVersion": 3,
            "position": [220, 0],
            "parameters": {
                "rules": {
                    "values": [
                        {
                            "conditions": {
                                "options": {
                                    "caseSensitive": True,
                                    "leftValue": "",
                                    "typeValidation": "strict",
                                },
                                "conditions": [
                                    {
                                        "leftValue": "={{ $json.body.operation }}",
                                        "rightValue": "log_event",
                                        "operator": {
                                            "type": "string",
                                            "operation": "equals",
                                        },
                                    }
                                ],
                                "combinator": "and",
                            },
                            "renameOutput": "log_event",
                        },
                        {
                            "conditions": {
                                "options": {
                                    "caseSensitive": True,
                                    "leftValue": "",
                                    "typeValidation": "strict",
                                },
                                "conditions": [
                                    {
                                        "leftValue": "={{ $json.body.operation }}",
                                        "rightValue": "get_stats",
                                        "operator": {
                                            "type": "string",
                                            "operation": "equals",
                                        },
                                    }
                                ],
                                "combinator": "and",
                            },
                            "renameOutput": "get_stats",
                        },
                    ]
                },
                "options": {},
            },
        },
        {
            "id": "analytics-log",
            "name": "Log Event",
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [480, -100],
            "parameters": {"jsCode": PLACEHOLDER_JS},
        },
        {
            "id": "analytics-stats",
            "name": "Get Stats",
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [480, 100],
            "parameters": {"jsCode": PLACEHOLDER_JS},
        },
        {
            "id": "analytics-respond-log",
            "name": "Respond Log",
            "type": "n8n-nodes-base.respondToWebhook",
            "typeVersion": 1.1,
            "position": [700, -100],
            "parameters": {"options": {"responseCode": 200}},
        },
        {
            "id": "analytics-respond-stats",
            "name": "Respond Stats",
            "type": "n8n-nodes-base.respondToWebhook",
            "typeVersion": 1.1,
            "position": [700, 100],
            "parameters": {"options": {"responseCode": 200}},
        },
    ],
    "connections": {
        "Webhook": {
            "main": [[{"node": "Route Analytics", "type": "main", "index": 0}]]
        },
        "Route Analytics": {
            "main": [
                [{"node": "Log Event", "type": "main", "index": 0}],
                [{"node": "Get Stats", "type": "main", "index": 0}],
            ]
        },
        "Log Event": {
            "main": [[{"node": "Respond Log", "type": "main", "index": 0}]]
        },
        "Get Stats": {
            "main": [[{"node": "Respond Stats", "type": "main", "index": 0}]]
        },
    },
    "settings": {"executionOrder": "v1"},
    "staticData": None,
}

print("Step 1: Creating analytics workflow...")
result = api("POST", "/workflows", analytics_wf)
ANALYTICS_WF_ID = result.get("id")
if not ANALYTICS_WF_ID:
    print(f"  FAILED: {json.dumps(result, indent=2)}")
    sys.exit(1)
print(f"  Created: ID = {ANALYTICS_WF_ID}")
print(f"  URL: https://limble.app.n8n.cloud/workflow/{ANALYTICS_WF_ID}")


# ═══════════════════════════════════════════════════════════════
# STEP 2 — Update Code nodes with actual workflow ID
# ═══════════════════════════════════════════════════════════════

print("\nStep 2: Injecting workflow ID into Code nodes...")
for node in analytics_wf["nodes"]:
    if node["name"] == "Log Event":
        node["parameters"]["jsCode"] = inject(LOG_EVENT_JS, ANALYTICS_WF_ID)
    elif node["name"] == "Get Stats":
        node["parameters"]["jsCode"] = inject(GET_STATS_JS, ANALYTICS_WF_ID)

put_payload = {
    "name": analytics_wf["name"],
    "nodes": analytics_wf["nodes"],
    "connections": analytics_wf["connections"],
    "settings": analytics_wf["settings"],
    "staticData": analytics_wf["staticData"],
}
result = api("PUT", f"/workflows/{ANALYTICS_WF_ID}", put_payload)
if result.get("id"):
    print("  Code nodes updated successfully")
else:
    print(f"  FAILED: {json.dumps(result, indent=2)}")
    sys.exit(1)


# ═══════════════════════════════════════════════════════════════
# STEP 3 — Activate the analytics workflow
# ═══════════════════════════════════════════════════════════════

print("\nStep 3: Activating analytics workflow...")
put_payload["staticData"] = result.get("staticData")
result = api("PUT", f"/workflows/{ANALYTICS_WF_ID}", {**put_payload, "active": True})
active = result.get("active", False)
if not active:
    result = api("PATCH", f"/workflows/{ANALYTICS_WF_ID}", {"active": True})
    active = result.get("active", False)
if active:
    print("  Activated")
else:
    print(f"  WARNING: Could not activate via API. Activate manually in n8n UI.")
    print(f"  URL: https://limble.app.n8n.cloud/workflow/{ANALYTICS_WF_ID}")


# ═══════════════════════════════════════════════════════════════
# STEP 4 — Update main webhook: Parse & Validate + new operation
# ═══════════════════════════════════════════════════════════════

print("\nStep 4: Updating main webhook workflow...")
main_wf = api("GET", f"/workflows/{MAIN_WF_ID}")
if not main_wf.get("nodes"):
    print("  FAILED to fetch main workflow")
    sys.exit(1)

# 4a. Update Parse & Validate to log analytics events
UPDATED_PARSE_VALIDATE_JS = r"""
const input = $input.first().json;
const body = input.body || input;
const headers = input.headers || {};
const operation = body.operation;

if (!operation || typeof operation !== 'string') {
  return [{
    json: {
      __error: true,
      status: "error",
      message: "Missing or invalid 'operation' field. Send JSON with an 'operation' string."
    }
  }];
}

const REQUIRES_QUERY = ["search_knowledge_base", "search_confluence"];
if (REQUIRES_QUERY.includes(operation) && !body.query) {
  return [{
    json: {
      __error: true,
      status: "error",
      operation: operation,
      message: `${operation} requires a 'query' parameter.`
    }
  }];
}

if (operation === "get_confluence_page" && !body.page_id && !body.page_title) {
  return [{
    json: {
      __error: true,
      status: "error",
      operation: "get_confluence_page",
      message: "get_confluence_page requires 'page_id' or 'page_title'."
    }
  }];
}

const PROTECTED_OPS = ["seed_knowledge_base"];
const SEED_SECRET = "lim-seed-8f3a2b91";
if (PROTECTED_OPS.includes(operation) && body.secret !== SEED_SECRET) {
  return [{
    json: {
      __error: true,
      status: "error",
      operation: operation,
      message: "Unauthorized. seed_knowledge_base requires a valid 'secret' field."
    }
  }];
}

// Log analytics event (skip noisy/meta operations)
const SKIP_LOG = ['ping', 'get_usage_stats', 'seed_knowledge_base'];
if (!SKIP_LOG.includes(operation)) {
  try {
    await this.helpers.httpRequest({
      method: 'POST',
      url: '__ANALYTICS_WH_URL__',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        operation: 'log_event',
        ts: new Date().toISOString(),
        cid: headers['openai-conversation-id'] || null,
        uid: headers['openai-ephemeral-user-id'] || null,
        op: operation,
        src: body.source || null
      }),
      returnFullResponse: true,
      ignoreHttpStatusErrors: true
    });
  } catch (e) {
    // Analytics must never block the main request
  }
}

const params = { ...body };
delete params.operation;
delete params.secret;

return [{ json: { operation: operation, params: params } }];
""".strip().replace("__ANALYTICS_WH_URL__", ANALYTICS_WH_URL)

for node in main_wf["nodes"]:
    if node["name"] == "Parse & Validate":
        node["parameters"]["jsCode"] = UPDATED_PARSE_VALIDATE_JS
        print("  Updated Parse & Validate (analytics logging)")
        break

# 4b. Add get_usage_stats Code node
GET_USAGE_STATS_JS = r"""
const input = $input.first().json;
const period = (input.params && input.params.period) || 'this_month';

const resp = await this.helpers.httpRequest({
  method: 'POST',
  url: '__ANALYTICS_WH_URL__',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ operation: 'get_stats', period: period }),
  returnFullResponse: true,
  ignoreHttpStatusErrors: true
});

const result = typeof resp.body === 'string' ? JSON.parse(resp.body) : resp.body;
return [{ json: result }];
""".strip().replace("__ANALYTICS_WH_URL__", ANALYTICS_WH_URL)

main_wf["nodes"].append({
    "id": "get-usage-stats-1",
    "name": "Get Usage Stats",
    "type": "n8n-nodes-base.code",
    "typeVersion": 2,
    "position": [1120, 1800],
    "parameters": {"jsCode": GET_USAGE_STATS_JS},
})

main_wf["nodes"].append({
    "id": "respond-usage-stats-1",
    "name": "Respond Usage Stats",
    "type": "n8n-nodes-base.respondToWebhook",
    "typeVersion": 1.1,
    "position": [1520, 1800],
    "parameters": {"options": {"responseCode": 200}},
})
print("  Added Get Usage Stats + Respond Usage Stats nodes")

# 4c. Add switch rule for get_usage_stats
for node in main_wf["nodes"]:
    if node["name"] == "Route Operation":
        node["parameters"]["rules"]["values"].append({
            "conditions": {
                "options": {
                    "caseSensitive": True,
                    "leftValue": "",
                    "typeValidation": "strict",
                },
                "conditions": [
                    {
                        "leftValue": "={{ $json.operation }}",
                        "rightValue": "get_usage_stats",
                        "operator": {
                            "type": "string",
                            "operation": "equals",
                        },
                    }
                ],
                "combinator": "and",
            },
            "renameOutput": "get_usage_stats",
        })
        print("  Added get_usage_stats route to Switch node")
        break

# 4d. Wire connections
main_wf["connections"]["Route Operation"]["main"].append(
    [{"node": "Get Usage Stats", "type": "main", "index": 0}]
)
main_wf["connections"]["Get Usage Stats"] = {
    "main": [[{"node": "Respond Usage Stats", "type": "main", "index": 0}]]
}
print("  Wired connections")

# 4e. Update Unknown Operation handler to list get_usage_stats
for node in main_wf["nodes"]:
    if node["name"] == "Unknown Operation":
        node["parameters"]["jsCode"] = """
const input = $input.first().json;
const operation = input.operation || 'unknown';
return [{
  json: {
    status: "error",
    operation: operation,
    message: "Unknown operation: '" + operation + "'. Supported: ping, search_knowledge_base, search_confluence, get_confluence_page, refresh_knowledge_base, get_refresh_status, get_usage_stats"
  }
}];
""".strip()
        print("  Updated Unknown Operation handler")
        break

# 4f. PUT the updated main workflow
main_put = {
    k: main_wf[k]
    for k in ["name", "nodes", "connections", "settings", "staticData"]
    if k in main_wf
}
result = api("PUT", f"/workflows/{MAIN_WF_ID}", main_put)
if result.get("id") == MAIN_WF_ID:
    print("  Main workflow updated successfully")
else:
    print(f"  WARNING: PUT response: {json.dumps(result, indent=2)[:500]}")


# ═══════════════════════════════════════════════════════════════
# STEP 5 — Smoke test
# ═══════════════════════════════════════════════════════════════

print("\nStep 5: Smoke test...")
import time
time.sleep(2)

# Test analytics log_event
test_payload = {
    "operation": "log_event",
    "ts": "2026-03-05T12:00:00.000Z",
    "cid": "test-conversation-setup",
    "uid": "test-user-setup",
    "op": "search_knowledge_base",
    "src": "api_docs",
}
cmd = [
    "curl", "-s", "-X", "POST", ANALYTICS_WH_URL,
    "-H", "Content-Type: application/json",
    "-d", json.dumps(test_payload),
]
r = subprocess.run(cmd, capture_output=True, text=True)
print(f"  log_event: {r.stdout.strip()[:200]}")

time.sleep(1)

# Test get_stats
test_payload2 = {"operation": "get_stats", "period": "all"}
cmd2 = [
    "curl", "-s", "-X", "POST", ANALYTICS_WH_URL,
    "-H", "Content-Type: application/json",
    "-d", json.dumps(test_payload2),
]
r2 = subprocess.run(cmd2, capture_output=True, text=True)
print(f"  get_stats: {r2.stdout.strip()[:300]}")

# Test via main webhook
test_payload3 = {"operation": "get_usage_stats", "period": "all"}
cmd3 = [
    "curl", "-s", "-X", "POST",
    "https://limble.app.n8n.cloud/webhook/limble-oracle",
    "-H", "Content-Type: application/json",
    "-d", json.dumps(test_payload3),
]
r3 = subprocess.run(cmd3, capture_output=True, text=True)
print(f"  get_usage_stats (main): {r3.stdout.strip()[:300]}")


print(f"""
╔══════════════════════════════════════════════════════════════╗
║  Analytics setup complete!                                   ║
║                                                              ║
║  Analytics Workflow ID: {ANALYTICS_WF_ID:<37s}║
║  Webhook: {ANALYTICS_WH_URL:<49s}║
║                                                              ║
║  Main workflow updated with:                                 ║
║    - Analytics logging in Parse & Validate                   ║
║    - get_usage_stats operation                               ║
║                                                              ║
║  Next: Update openapi-schema.yaml, gpt-instructions.md,     ║
║        and PROJECT.md with the new workflow ID.              ║
╚══════════════════════════════════════════════════════════════╝
""")
