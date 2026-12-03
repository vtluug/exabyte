#!/usr/bin/env python3
"""Fill missing answer source links with Wikipedia articles or search links."""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CACHE = DATA / "source_links_cache.json"
UA = "ExabyteGame/1.0 (local educational project)"


def norm(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()


def search_titles(query):
    url = (
        "https://en.wikipedia.org/w/api.php?action=opensearch&namespace=0&limit=4&format=json&search="
        + urllib.parse.quote(query)
    )
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.load(response)
            return data[1] if len(data) > 1 else []
        except Exception as exc:
            last = exc
            time.sleep(0.6 * (attempt + 1))
    raise last


def choose(name, titles):
    target = norm(name)
    if not target:
        return None
    for title in titles:
        candidate = norm(title)
        if not candidate:
            continue
        if candidate == target:
            return title
        if candidate.startswith(target + " ") or target.startswith(candidate + " "):
            return title
        if len(target) >= 4 and target in candidate:
            return title
    return None


def resolve(name, short):
    for query in (name, f"{name} {short}"):
        try:
            titles = search_titles(query)
        except Exception:
            continue
        picked = choose(name, titles)
        if picked:
            return {"wiki": picked}
    return {"url": "https://en.wikipedia.org/w/index.php?search=" + urllib.parse.quote(f"{name} {short}")}


def main():
    data = json.loads((DATA / "questions.json").read_text())
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    todo = []
    for question in data["questions"]:
        short = question["short"]
        for answer in question["answers"]:
            if answer.get("wiki") or answer.get("url"):
                continue
            key = f"{question['id']}::{answer['name']}"
            if key in cache:
                continue
            todo.append((key, answer["name"], short))

    print(f"resolving {len(todo)} missing sources")
    done = 0
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(resolve, name, short): key for key, name, short in todo}
        for future in as_completed(futures):
            key = futures[future]
            try:
                cache[key] = future.result()
            except Exception:
                cache[key] = {"url": "https://en.wikipedia.org/w/index.php?search=" + urllib.parse.quote(key.split("::", 1)[1])}
            done += 1
            if done % 100 == 0:
                CACHE.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n")
                print(f"  {done}/{len(todo)}")

    CACHE.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n")

    filled = 0
    fallback = 0
    for question in data["questions"]:
        for answer in question["answers"]:
            if answer.get("wiki") or answer.get("url"):
                continue
            key = f"{question['id']}::{answer['name']}"
            result = cache.get(key)
            if not result:
                continue
            if result.get("wiki"):
                answer["wiki"] = result["wiki"]
                filled += 1
            else:
                answer["url"] = result["url"]
                fallback += 1
    (DATA / "questions.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"filled {filled} Wikipedia links and {fallback} search links")


if __name__ == "__main__":
    sys.exit(main())
