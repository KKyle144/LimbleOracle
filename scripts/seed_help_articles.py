#!/usr/bin/env python3
"""
Crawl the Limble Help Center (Intercom), extract article text,
and seed into the Limble Oracle knowledge base via the seed_knowledge_base webhook.
"""

import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone

from utils import (
    curl_get_text,
    html_to_text,
    print_sample,
    require_env,
    seed_documents,
)

HELP_CENTER_URL = "https://help.limblecmms.com/en/"
CRAWL_DELAY = 1  # seconds between requests, per robots.txt


# ---------------------------------------------------------------------------
# Date helpers
# ---------------------------------------------------------------------------

def parse_relative_date(text: str) -> str:
    """
    Convert Intercom's relative date string (e.g. 'Updated over 8 months ago')
    into an approximate ISO 8601 date string (YYYY-MM-DD).
    Returns empty string if the text can't be parsed.
    """
    if not text:
        return ""
    t = text.lower().strip()

    now = datetime.now(timezone.utc)

    if "just now" in t or "few seconds" in t or "few minutes" in t:
        return now.strftime("%Y-%m-%d")

    m = re.search(r"(\d+|an?)\s+(second|minute|hour|day|week|month|year)s?", t)
    if not m:
        return ""

    num_str, unit = m.group(1), m.group(2)
    num = 1 if num_str.startswith("a") else int(num_str)

    if unit == "second":
        delta = timedelta(seconds=num)
    elif unit == "minute":
        delta = timedelta(minutes=num)
    elif unit == "hour":
        delta = timedelta(hours=num)
    elif unit == "day":
        delta = timedelta(days=num)
    elif unit == "week":
        delta = timedelta(weeks=num)
    elif unit == "month":
        delta = timedelta(days=num * 30)
    elif unit == "year":
        delta = timedelta(days=num * 365)
    else:
        return ""

    return (now - delta).strftime("%Y-%m-%d")


# ---------------------------------------------------------------------------
# Discovery: find all article URLs by crawling collection pages
# ---------------------------------------------------------------------------

def discover_collection_urls(homepage_html: str) -> list[dict]:
    """Parse __NEXT_DATA__ JSON from homepage to get collection URLs and names."""
    match = re.search(
        r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',
        homepage_html, re.DOTALL,
    )
    if not match:
        print("ERROR: Could not find __NEXT_DATA__ on homepage")
        sys.exit(1)

    data = json.loads(match.group(1))
    collections = (
        data.get("props", {})
        .get("pageProps", {})
        .get("home", {})
        .get("collections", [])
    )
    return [
        {"name": c["name"], "url": c["url"], "article_count": c.get("articleCount", 0)}
        for c in collections
    ]


def extract_links(html: str, pattern: str) -> set[str]:
    """Extract unique URLs matching a regex pattern from HTML."""
    return set(re.findall(pattern, html))


ARTICLE_URL_RE = r'href="(https://help\.limblecmms\.com/en/articles/[^"]+)"'
SUBCOLLECTION_URL_RE = r'href="(https://help\.limblecmms\.com/en/collections/[^"]+)"'


def discover_all_article_urls(collections: list[dict]) -> list[str]:
    """Crawl collection and subcollection pages to find all article URLs."""
    all_article_urls: set[str] = set()
    visited_collections: set[str] = set()

    for coll in collections:
        url = coll["url"]
        if url in visited_collections:
            continue
        visited_collections.add(url)

        print(f"  Crawling collection: {coll['name']} ({coll.get('article_count', '?')} articles)")
        time.sleep(CRAWL_DELAY)
        html = curl_get_text(url)

        article_urls = extract_links(html, ARTICLE_URL_RE)
        all_article_urls.update(article_urls)

        subcollection_urls = extract_links(html, SUBCOLLECTION_URL_RE)
        subcollection_urls -= visited_collections

        for sub_url in subcollection_urls:
            visited_collections.add(sub_url)
            slug = sub_url.split("/")[-1]
            print(f"    Subcollection: {slug}")
            time.sleep(CRAWL_DELAY)
            sub_html = curl_get_text(sub_url)
            sub_articles = extract_links(sub_html, ARTICLE_URL_RE)
            all_article_urls.update(sub_articles)

    return sorted(all_article_urls)


# ---------------------------------------------------------------------------
# Article extraction
# ---------------------------------------------------------------------------

def extract_article(html: str, url: str) -> dict | None:
    """Extract title, clean text, and last_updated from an article page."""
    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.DOTALL)
    title = "Untitled"
    if title_match:
        title = title_match.group(1).strip()
        title = title.replace(" | Limble CMMS Help Center", "")
        title = re.sub(r"<[^>]+>", "", title)

    article_match = re.search(r"<article[^>]*>(.*?)</article>", html, re.DOTALL)
    if not article_match:
        return None

    body_html = article_match.group(1)
    text = html_to_text(body_html, preserve_lists=True)

    if not text or len(text) < 20:
        return None

    full_text = f"{title}\n\n{text}"

    last_updated = ""
    nd_match = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.DOTALL)
    if nd_match:
        try:
            nd = json.loads(nd_match.group(1))
            raw_date = (
                nd.get("props", {})
                .get("pageProps", {})
                .get("articleContent", {})
                .get("lastUpdated", "")
            )
            last_updated = parse_relative_date(raw_date)
        except Exception as e:
            print(f"    WARN: Could not parse last_updated from __NEXT_DATA__: {e}")

    return {
        "title": title,
        "text": full_text,
        "source": "help_articles",
        "url": url,
        "last_updated": last_updated,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    env = require_env("WEBHOOK_URL", "SEED_SECRET")

    print("Fetching help center homepage...")
    homepage_html = curl_get_text(HELP_CENTER_URL)
    collections = discover_collection_urls(homepage_html)
    total_expected = sum(c.get("article_count", 0) for c in collections)
    print(f"  Found {len(collections)} collections ({total_expected} articles expected)\n")

    print("Discovering article URLs...")
    article_urls = discover_all_article_urls(collections)
    print(f"\n  Discovered {len(article_urls)} unique article URLs\n")

    if not article_urls:
        print("ERROR: No article URLs discovered")
        sys.exit(1)

    print("Extracting articles...")
    docs: list[dict] = []
    failed: list[str] = []

    for i, url in enumerate(article_urls, 1):
        slug = url.split("/")[-1]
        short = slug[:60] + "..." if len(slug) > 60 else slug
        print(f"  [{i}/{len(article_urls)}] {short}")
        time.sleep(CRAWL_DELAY)

        try:
            html = curl_get_text(url)
            doc = extract_article(html, url)
            if doc:
                docs.append(doc)
            else:
                print(f"    WARNING: No article content found")
                failed.append(url)
        except Exception as e:
            print(f"    ERROR: {e}")
            failed.append(url)

    print(f"\n  Extracted {len(docs)} articles ({len(failed)} failed)\n")

    if not docs:
        print("ERROR: No documents extracted")
        sys.exit(1)

    print_sample(docs)

    seed_documents(
        docs,
        env["WEBHOOK_URL"],
        env["SEED_SECRET"],
        label="help articles",
    )

    if failed:
        print(f"\nFailed URLs ({len(failed)}):")
        for u in failed:
            print(f"  {u}")


if __name__ == "__main__":
    main()
