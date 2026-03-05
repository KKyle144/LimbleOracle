"""
Shared utilities for Limble Oracle seeder scripts.

Provides: .env loading, curl-based HTTP helpers, and HTML-to-text conversion.
"""

import json
import re
import subprocess
import sys
import tempfile
import time
from html.parser import HTMLParser
from pathlib import Path

DOTENV_PATH = Path(__file__).resolve().parent.parent / ".env"


# ---------------------------------------------------------------------------
# .env loader
# ---------------------------------------------------------------------------

def load_env() -> dict[str, str]:
    """Load key=value pairs from the project .env file."""
    env: dict[str, str] = {}
    if DOTENV_PATH.exists():
        for line in DOTENV_PATH.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env


def require_env(*keys: str) -> dict[str, str]:
    """Load .env and exit with a clear error if any required keys are missing."""
    env = load_env()
    missing = [k for k in keys if not env.get(k)]
    if missing:
        print(f"ERROR: Missing required .env keys: {', '.join(missing)}")
        sys.exit(1)
    return env


# ---------------------------------------------------------------------------
# HTTP helpers (curl — avoids macOS SSL issues with urllib)
# ---------------------------------------------------------------------------

_CONNECT_TIMEOUT = "10"
_MAX_TIME = "120"
_MAX_RETRIES = 3
_RETRY_BACKOFF = [2, 4, 8]


def _run_curl_with_retry(cmd: list[str], url: str) -> subprocess.CompletedProcess:
    """Run a curl command with retries and exponential backoff on transient failures."""
    last_exc: Exception | None = None
    for attempt in range(_MAX_RETRIES):
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return result
        except subprocess.CalledProcessError as e:
            last_exc = e
            if attempt < _MAX_RETRIES - 1:
                wait = _RETRY_BACKOFF[attempt]
                print(f"  WARN: curl failed for {url} (attempt {attempt + 1}/{_MAX_RETRIES}), retrying in {wait}s...")
                time.sleep(wait)
    raise last_exc  # type: ignore[misc]


def curl_get(url: str, headers: dict[str, str] | None = None) -> dict:
    """GET a URL, return parsed JSON."""
    cmd = ["curl", "-s", "--connect-timeout", _CONNECT_TIMEOUT, "--max-time", _MAX_TIME, url]
    for k, v in (headers or {}).items():
        cmd += ["-H", f"{k}: {v}"]
    result = _run_curl_with_retry(cmd, url)
    return _parse_json_response(result.stdout, url)


def curl_get_text(url: str) -> str:
    """GET a URL, return raw text (follows redirects)."""
    cmd = ["curl", "-s", "-L", "--connect-timeout", _CONNECT_TIMEOUT, "--max-time", _MAX_TIME, url]
    result = _run_curl_with_retry(cmd, url)
    return result.stdout


def curl_post(url: str, payload: dict) -> dict:
    """POST JSON to a URL, return parsed JSON. Uses a temp file to avoid shell escaping."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", prefix="oracle_seed_", delete=False
    ) as tmp:
        json.dump(payload, tmp)
        tmp_path = Path(tmp.name)

    try:
        cmd = [
            "curl", "-s", "-X", "POST", url,
            "--connect-timeout", _CONNECT_TIMEOUT, "--max-time", _MAX_TIME,
            "-H", "Content-Type: application/json",
            "-d", f"@{tmp_path}",
        ]
        result = _run_curl_with_retry(cmd, url)
        return _parse_json_response(result.stdout, url)
    finally:
        tmp_path.unlink(missing_ok=True)


def _parse_json_response(raw: str, url: str) -> dict:
    """Parse JSON from a curl response, with a helpful error on failure."""
    text = raw.strip()
    if not text:
        return {}
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        preview = text[:300] + ("..." if len(text) > 300 else "")
        print(f"ERROR: Non-JSON response from {url}:\n  {preview}\n  Parse error: {e}")
        sys.exit(1)


# ---------------------------------------------------------------------------
# HTML → plain text
# ---------------------------------------------------------------------------

class _HTMLToText(HTMLParser):
    """
    HTML-to-text converter that preserves table structure and list formatting.

    Set `preserve_lists=True` for richer list handling (used by help article parser).
    """

    def __init__(self, *, preserve_lists: bool = False):
        super().__init__()
        self._pieces: list[str] = []
        self._in_table = False
        self._in_row = False
        self._row_cells: list[str] = []
        self._cell_text: list[str] = []
        self._skip = False
        self._preserve_lists = preserve_lists
        self._in_list_item = False

    def handle_starttag(self, tag, attrs):
        if tag in ("table", "tbody"):
            self._in_table = True
        elif tag == "tr":
            self._in_row = True
            self._row_cells = []
        elif tag in ("td", "th"):
            self._cell_text = []
        elif tag == "br":
            if not self._in_table:
                self._pieces.append("\n")
        elif tag in ("p", "div"):
            if not self._in_table:
                self._pieces.append("\n")
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            if self._preserve_lists:
                self._pieces.append("\n\n")
        elif tag == "li" and self._preserve_lists:
            self._pieces.append("\n- ")
            self._in_list_item = True
        elif tag in ("ul", "ol") and self._preserve_lists:
            self._pieces.append("\n")
        elif tag in ("script", "style"):
            self._skip = True

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip = False
        elif tag in ("td", "th"):
            self._row_cells.append(" ".join(self._cell_text).strip())
            self._cell_text = []
        elif tag == "tr":
            if self._row_cells:
                self._pieces.append(" | ".join(self._row_cells))
                self._pieces.append("\n")
            self._in_row = False
        elif tag in ("table", "tbody"):
            self._in_table = False
        elif tag in ("p",) and not self._in_table:
            self._pieces.append("\n")
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self._preserve_lists:
            self._pieces.append("\n")
        elif tag == "li" and self._preserve_lists:
            self._in_list_item = False

    def handle_data(self, data):
        if self._skip:
            return
        text = data.strip()
        if not text:
            return
        if self._in_row:
            self._cell_text.append(text)
        else:
            self._pieces.append(text)

    def get_text(self) -> str:
        raw = " ".join(self._pieces)
        raw = re.sub(r"[ \t]+", " ", raw)
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip()


def html_to_text(html: str, *, preserve_lists: bool = False) -> str:
    """Convert HTML to plain text. Set preserve_lists=True for richer list/heading output."""
    parser = _HTMLToText(preserve_lists=preserve_lists)
    parser.feed(html)
    return parser.get_text()


# ---------------------------------------------------------------------------
# Batched seeding helper
# ---------------------------------------------------------------------------

def print_sample(docs: list[dict], *, max_chars: int = 500) -> None:
    """Print a preview of the first document for verification."""
    if not docs:
        return
    print(f"--- Sample: {docs[0]['title']} ---")
    print(docs[0]["text"][:max_chars])
    print("---\n")


def seed_documents(
    docs: list[dict],
    webhook_url: str,
    seed_secret: str,
    *,
    batch_size: int = 500,
    label: str = "documents",
) -> None:
    """Seed documents into the KB in batches, with progress output."""
    if not docs:
        print(f"ERROR: No {label} to seed — aborting.")
        sys.exit(1)

    total_batches = (len(docs) + batch_size - 1) // batch_size
    print(f"Seeding {len(docs)} {label} in {total_batches} batch(es) of up to {batch_size}...")

    last_stored = "?"
    for i in range(0, len(docs), batch_size):
        batch = docs[i : i + batch_size]
        batch_num = i // batch_size + 1
        print(f"  Batch {batch_num}/{total_batches}: {len(batch)} docs...")

        payload = {
            "operation": "seed_knowledge_base",
            "secret": seed_secret,
            "documents": batch,
        }
        resp = curl_post(webhook_url, payload)
        status = resp.get("status", "?")
        msg = resp.get("message", "")
        last_stored = resp.get("stats", {}).get("total_documents", "?")
        print(f"    status={status}, message={msg}, total_stored={last_stored}")

        if status == "error":
            print(f"  ERROR on batch {batch_num}: {resp}")
            sys.exit(1)

    print(f"\nDone! Seeded {len(docs)} {label} into the knowledge base (total KB docs: {last_stored}).")
