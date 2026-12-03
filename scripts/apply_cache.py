#!/usr/bin/env python3
"""Merge cached Wikipedia API responses into the candidate list."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CACHE = DATA / "cache"


def main():
    cats = json.loads((DATA / "candidates.json").read_text())
    pages = {}
    redirects = {}
    for cache_file in sorted(list(CACHE.glob("enrich2-*.json")) + list(CACHE.glob("missing-*.json"))):
        try:
            responses = json.loads(cache_file.read_text())
        except Exception:
            continue
        for data in responses:
            query = data.get("query", {})
            for x in query.get("redirects", []):
                redirects[x["from"]] = x["to"]
            for x in query.get("normalized", []):
                redirects.setdefault(x["from"], x["to"])
            for page in query.get("pages", []):
                if page.get("missing"):
                    continue
                entry = pages.setdefault(page["title"], {"title": page["title"], "pageviews": {}, "extract": "", "pageid": None})
                entry["pageviews"].update({k: v for k, v in (page.get("pageviews") or {}).items() if v})
                if len(page.get("extract") or "") > len(entry.get("extract") or ""):
                    entry["extract"] = page["extract"]
                if page.get("pageid"):
                    entry["pageid"] = page["pageid"]

    def resolve(t):
        for _ in range(4):
            if t in redirects:
                t = redirects[t]
            else:
                break
        return t

    total = known = 0
    for arr in cats.values():
        for it in arr:
            total += 1
            page = None
            if it.get("wiki"):
                page = pages.get(it["wiki"]) or pages.get(resolve(it["wiki"]))
            if page:
                known += 1
                it["views"] = sum(page["pageviews"].values())
                it["desc"] = re.sub(r"\s+", " ", page.get("extract") or "").strip()[:600]
                it["pageid"] = page.get("pageid")
                it["page_title"] = page.get("title")
                it["exists"] = True
                it["views_known"] = bool(page["pageviews"])
            else:
                it["views"] = 0
                it["desc"] = ""
                it["pageid"] = None
                it["page_title"] = None
                it["exists"] = False
                it["views_known"] = False
    (DATA / "candidates_enriched.json").write_text(json.dumps(cats, indent=2) + "\n")
    print(f"{known}/{total} candidates have cached Wikipedia data")
    for cat, arr in cats.items():
        print(f"{cat:10} {len(arr):4}  known {sum(1 for x in arr if x['exists']):4}  views {sum(1 for x in arr if x.get('views_known')):4}")


if __name__ == "__main__":
    main()
