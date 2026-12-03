#!/usr/bin/env python3
"""Fetch Wikipedia data only for candidates not covered by the cache."""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CACHE = DATA / "cache"
CACHE.mkdir(exist_ok=True)
UA = "KrillionTechGame/1.0 (local educational project; contact: none)"


def api(params):
    params = {"format": "json", "formatversion": "2", **params}
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            wait = 20 * (attempt + 1)
            print(f"    429, sleeping {wait}s", flush=True)
            time.sleep(wait)


def main():
    cats = json.loads((DATA / "candidates_enriched.json").read_text())
    items = [it for arr in cats.values() for it in arr]
    missing = sorted({it["wiki"] for it in items if it.get("wiki") and not it.get("exists")})
    # Also fill in pages we know about but for which we never got an extract.
    empty_desc = sorted({it["wiki"] for it in items if it.get("wiki") and it.get("exists") and not it.get("desc")})
    titles = sorted(set(missing + empty_desc))
    print(f"{len(titles)} titles to fetch ({len(missing)} missing pages, {len(empty_desc)} no extract)", flush=True)

    pages = {}
    redirects = {}
    batch_size = 20
    for i in range(0, len(titles), batch_size):
        batch = titles[i : i + batch_size]
        cache_file = CACHE / f"missing-{i:05d}.json"
        if cache_file.exists():
            responses = json.loads(cache_file.read_text())
        else:
            base = {
                "action": "query",
                "prop": "pageviews|extracts",
                "exintro": "1",
                "explaintext": "1",
                "pvipdays": "60",
                "redirects": "1",
                "titles": "|".join(batch),
            }
            responses = []
            params = dict(base)
            while True:
                data = api(params)
                responses.append(data)
                if "continue" not in data:
                    break
                params = {**base, **data["continue"]}
                time.sleep(1.0)
            cache_file.write_text(json.dumps(responses, indent=2) + "\n")
            time.sleep(1.5)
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
        print(f"  batch {i // batch_size + 1}/{(len(titles) + batch_size - 1) // batch_size}", flush=True)

    def resolve(t):
        for _ in range(4):
            if t in redirects and redirects[t] != t:
                t = redirects[t]
            else:
                break
        return t

    for arr in cats.values():
        for it in arr:
            if not it.get("wiki"):
                continue
            page = pages.get(it["wiki"]) or pages.get(resolve(it["wiki"]))
            if not page:
                continue
            it["views"] = sum(page["pageviews"].values())
            it["desc"] = re.sub(r"\s+", " ", page.get("extract") or "").strip()[:600]
            it["pageid"] = page.get("pageid")
            it["page_title"] = page.get("title")
            it["exists"] = True
            it["views_known"] = bool(page["pageviews"])
    (DATA / "candidates_enriched.json").write_text(json.dumps(cats, indent=2) + "\n")
    print("updated candidates_enriched.json", flush=True)
    for cat, arr in cats.items():
        print(f"{cat:10} {len(arr):4}  known {sum(1 for x in arr if x['exists']):4}  views {sum(1 for x in arr if x.get('views_known')):4}", flush=True)


if __name__ == "__main__":
    main()
