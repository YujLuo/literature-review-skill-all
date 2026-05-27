#!/usr/bin/env python3
"""Search Google Scholar via Serper API and output JSONL paper metadata.

Self-contained: uses only stdlib (urllib, json, os).

Usage:
    python search_google_scholar.py --query "transformer attention" --max-results 10
    python search_google_scholar.py --query "LLM agent" --max-results 20 --gl cn
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error

API_URL = "https://google.serper.dev/scholar"


def search(query: str, max_results: int = 10, gl: str = "cn", hl: str = "zh-CN") -> list[dict]:
    api_key = os.environ.get("SERPER_API_KEY")
    if not api_key:
        print("ERROR: SERPER_API_KEY environment variable not set", file=sys.stderr)
        sys.exit(1)

    payload = json.dumps({"q": query, "num": min(max_results, 20), "gl": gl, "hl": hl}).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "X-API-KEY": api_key,
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"ERROR: HTTP {e.code} — {body[:300]}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    results = data.get("organic", [])
    papers = []
    for item in results:
        papers.append({
            "title": item.get("title", ""),
            "url": item.get("link", ""),
            "snippet": item.get("snippet", item.get("description", "")),
            "authors": item.get("authors", ""),
            "year": item.get("year", ""),
            "publication": item.get("publicationInfo", ""),
            "citation_count": item.get("citedBy", 0),
        })

    return papers


def main():
    parser = argparse.ArgumentParser(description="Search Google Scholar via Serper API")
    parser.add_argument("--query", "-q", required=True, help="Search query")
    parser.add_argument("--max-results", "-n", type=int, default=10, help="Max results (default 10, max 20)")
    parser.add_argument("--gl", default="cn", help="Country code (default cn)")
    parser.add_argument("--hl", default="zh-CN", help="Language code (default zh-CN)")
    args = parser.parse_args()

    papers = search(args.query, max_results=args.max_results, gl=args.gl, hl=args.hl)

    for paper in papers:
        print(json.dumps(paper, ensure_ascii=False))


if __name__ == "__main__":
    main()
