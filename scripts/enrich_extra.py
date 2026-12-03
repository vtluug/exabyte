#!/usr/bin/env python3
"""Fetch Wikipedia pageviews for the extra prompt packs and cache the result."""
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
GRADES = ROOT / "grades" / "extra"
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


def load_outputs():
    cats = []
    for path in sorted(GRADES.glob("out-*.json")):
        try:
            data = json.loads(path.read_text())
        except Exception as e:
            print(f"skip {path.name}: {e}", flush=True)
            continue
        if data.get("category") and data.get("answers"):
            cats.append(data)
    return cats


def main():
    cats = load_outputs()
    if not cats:
        raise SystemExit("No grades/extra/out-*.json files found yet")

    titles = set()
    for cat in cats:
        for a in cat.get("answers", []):
            wiki = (a.get("wiki") or "").strip().replace("_", " ")
            if "wikipedia.org/wiki/" in wiki:
                wiki = unquote(wiki.split("/wiki/", 1)[1]).split("#")[0].replace("_", " ")
            if wiki and not wiki.startswith("http"):
                titles.add(wiki)
    titles = sorted(titles)
    print(f"{len(cats)} categories, {len(titles)} unique wiki titles", flush=True)

    pages = {}
    redirects = {}
    batch_size = 20
    for i in range(0, len(titles), batch_size):
        batch = titles[i : i + batch_size]
        key = hashlib.sha1("\n".join(batch).encode()).hexdigest()[:16]
        cache_file = CACHE / f"extra-{key}.json"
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
            q = data.get("query", {})
            for x in q.get("redirects", []):
                redirects[x["from"]] = x["to"]
            for x in q.get("normalized", []):
                redirects.setdefault(x["from"], x["to"])
            for p in q.get("pages", []):
                if p.get("missing"):
                    continue
                entry = pages.setdefault(p["title"], {"title": p["title"], "pageviews": {}, "extract": ""})
                entry["pageviews"].update({k: v for k, v in (p.get("pageviews") or {}).items() if v})
                if len(p.get("extract") or "") > len(entry.get("extract") or ""):
                    entry["extract"] = p["extract"]
        print(f"  batch {i // batch_size + 1}/{(len(titles) + batch_size - 1) // batch_size}", flush=True)

    def resolve(t):
        for _ in range(4):
            if t in redirects and redirects[t] != t:
                t = redirects[t]
            else:
                break
        return t

    for cat in cats:
        for a in cat.get("answers", []):
            wiki = (a.get("wiki") or "").strip().replace("_", " ")
            if "wikipedia.org/wiki/" in wiki:
                wiki = unquote(wiki.split("/wiki/", 1)[1]).split("#")[0].replace("_", " ")
            page = pages.get(wiki) or pages.get(resolve(wiki)) if wiki and not wiki.startswith("http") else None
            if page:
                a["views"] = sum(page["pageviews"].values())
                a["page_title"] = page["title"]
                if not a.get("desc") and page.get("extract"):
                    a["desc"] = re.sub(r"\s+", " ", page["extract"]).strip()[:220]
            else:
                a["views"] = 0
                a["page_title"] = None

    (DATA / "extra_enriched.json").write_text(json.dumps({"categories": cats}, indent=2) + "\n")
    print("wrote data/extra_enriched.json", flush=True)
    for cat in cats:
        known = sum(1 for a in cat.get("answers", []) if a.get("views"))
        print(f"  {cat['category']:14} {len(cat.get('answers', [])):3} answers, {known:3} with views", flush=True)


if __name__ == "__main__":
    main()
