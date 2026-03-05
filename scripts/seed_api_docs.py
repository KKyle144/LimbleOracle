#!/usr/bin/env python3
"""
Fetch the Limble API V2 Postman collection, extract endpoint documentation,
and seed it into the Limble Oracle knowledge base via the seed_knowledge_base webhook.
"""

import re
import sys

from utils import (
    curl_get,
    html_to_text,
    print_sample,
    require_env,
    seed_documents,
)

POSTMAN_API_BASE = "https://api.getpostman.com"
DOCS_URL = "https://apidocs.limblecmms.com"


# ---------------------------------------------------------------------------
# Collection parsing
# ---------------------------------------------------------------------------

METHOD_ACTION_SYNONYMS = {
    "POST": "Action: create, new, add",
    "PATCH": "Action: update, edit, modify, change",
    "PUT": "Action: add, attach, upload, set, replace",
    "DELETE": "Action: delete, remove, detach",
    "GET": "Action: get, list, fetch, retrieve, read, view, query",
}

TERMINOLOGY_ALIASES = {
    "tasks": "Also known as: work orders, WOs, maintenance tasks",
    "tasks > labor": "Also known as: time tracking, labor hours, technician time",
    "tasks > work request submissions": "Also known as: work requests, WRs, service requests",
    "tasks > instructions": "Also known as: checklists, procedures, inspection steps",
    "tasks > invoices": "Also known as: billing, costs",
    "tasks > comments": "Also known as: notes, task notes",
    "assets": "Also known as: equipment, machines, devices",
    "parts": "Also known as: spare parts, inventory, MRO supplies",
    "locations": "Also known as: sites, facilities, buildings",
    "vendors": "Also known as: suppliers, service providers, contractors",
    "purchase orders": "Also known as: POs, procurement",
    "webhooks": "Also known as: integrations, callbacks, event notifications",
}


def normalize_url(raw_url: str) -> str:
    """Strip Postman variables and query params, keep the /v2/... path."""
    path = re.sub(r"\{\{[^}]+\}\}://\{\{[^}]+\}\}(:\{\{[^}]+\}\})?", "", raw_url)
    path = path.split("?")[0]
    path = path.rstrip("/")
    return path or raw_url


def format_endpoint(item: dict, breadcrumb: str) -> dict | None:
    """Convert a Postman request item into a knowledge-base document."""
    req = item.get("request")
    if not req:
        return None

    method = req.get("method", "?")
    url_obj = req.get("url", {})
    if isinstance(url_obj, str):
        url_raw = url_obj
        query_params = []
        path_vars = []
    else:
        url_raw = url_obj.get("raw", "")
        query_params = url_obj.get("query", []) or []
        path_vars = url_obj.get("variable", []) or []

    path = normalize_url(url_raw)
    item_name = item.get("name", "")
    title = f"{method} {path}"
    if item_name:
        title += f" - {item_name}"

    parts = [title]

    action_syn = METHOD_ACTION_SYNONYMS.get(method, "")
    if action_syn:
        parts.append(action_syn)

    if breadcrumb:
        parts.append(f"Category: {breadcrumb}")
        alias_key = breadcrumb.lower()
        for key, alias_text in TERMINOLOGY_ALIASES.items():
            if alias_key == key or alias_key.startswith(key + " >"):
                parts.append(alias_text)
                break

    raw_desc = item.get("description", "") or req.get("description", "") or ""
    if raw_desc:
        clean_desc = html_to_text(raw_desc) if "<" in raw_desc else raw_desc
        parts.append(f"Description: {clean_desc}")

    if path_vars:
        lines = []
        for v in path_vars:
            desc = v.get("description", "") or ""
            lines.append(f"  - {v.get('key', '?')}: {desc}")
        if any(line.strip(" -") for line in lines):
            parts.append("Path Parameters:\n" + "\n".join(lines))

    enabled_qp = [p for p in query_params if not p.get("disabled")]
    disabled_qp = [p for p in query_params if p.get("disabled")]
    all_qp = enabled_qp + disabled_qp
    if all_qp:
        lines = []
        for p in all_qp:
            desc = p.get("description", "")
            if isinstance(desc, dict):
                desc = desc.get("content", "")
            disabled = " (disabled by default)" if p.get("disabled") else ""
            lines.append(f"  - {p.get('key', '?')}{disabled}: {desc}")
        parts.append("Query Parameters:\n" + "\n".join(lines))

    body_obj = req.get("body", {}) or {}
    body_mode = body_obj.get("mode")
    if body_mode == "raw":
        raw_body = body_obj.get("raw", "").strip()
        if raw_body:
            if len(raw_body) > 600:
                raw_body = raw_body[:600] + "\n  ...(truncated)"
            parts.append(f"Request Body:\n{raw_body}")
    elif body_mode == "formdata":
        fd = body_obj.get("formdata", []) or []
        if fd:
            lines = []
            for f in fd:
                desc = f.get("description", "") or ""
                lines.append(f"  - {f.get('key', '?')} ({f.get('type', 'text')}): {desc}")
            parts.append("Request Body (form-data):\n" + "\n".join(lines))

    responses = item.get("response", []) or []
    for resp in responses:
        resp_body = resp.get("body") or ""
        status = resp.get("code", "?")
        if resp_body:
            if len(resp_body) > 500:
                resp_body = resp_body[:500] + "\n  ...(truncated)"
            parts.append(f"Response Example ({status}):\n{resp_body}")
            break
        elif status:
            parts.append(f"Response: {status} {resp.get('status', '')}")
            break

    text = "\n\n".join(parts)

    raw_updated = item.get("updatedAt", "")
    last_updated = raw_updated[:10] if raw_updated else ""

    return {
        "title": title,
        "text": text,
        "source": "api_docs",
        "url": DOCS_URL,
        "last_updated": last_updated,
    }


def walk_collection(items: list, breadcrumb: str = "") -> list[dict]:
    """Recursively walk collection items, yielding documents."""
    docs = []
    for item in items:
        name = item.get("name", "")
        if "item" in item:
            child_crumb = f"{breadcrumb} > {name}" if breadcrumb else name
            if child_crumb.startswith("Routes > "):
                child_crumb = child_crumb[len("Routes > "):]
            elif child_crumb == "Routes":
                child_crumb = ""
            docs.extend(walk_collection(item["item"], child_crumb))
        elif "request" in item:
            doc = format_endpoint(item, breadcrumb)
            if doc:
                docs.append(doc)
    return docs


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    env = require_env("POSTMAN_API_KEY", "POSTMAN_COLLECTION_UID", "WEBHOOK_URL", "SEED_SECRET")
    api_key = env["POSTMAN_API_KEY"]
    collection_uid = env["POSTMAN_COLLECTION_UID"]

    print(f"Fetching collection {collection_uid} from Postman API...")
    data = curl_get(
        f"{POSTMAN_API_BASE}/collections/{collection_uid}",
        {"X-API-Key": api_key},
    )
    collection = data.get("collection", {})
    items = collection.get("item", [])
    print(f"  Collection: {collection.get('info', {}).get('name', '?')}")

    print("Parsing endpoints...")
    docs = walk_collection(items)
    print(f"  Extracted {len(docs)} endpoint documents")

    if not docs:
        print("ERROR: No documents extracted")
        sys.exit(1)

    print_sample(docs)

    seed_documents(
        docs,
        env["WEBHOOK_URL"],
        env["SEED_SECRET"],
        label="API doc endpoints",
    )


if __name__ == "__main__":
    main()
