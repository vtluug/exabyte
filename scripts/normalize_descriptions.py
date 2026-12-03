#!/usr/bin/env python3
"""Normalize answer descriptions to a consistent one-sentence style."""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CACHE = DATA / "desc_extracts_cache.json"
UA = "ExabyteGame/1.0 (local educational project)"

ABBREVIATIONS = [
    "e.g.", "i.e.", "etc.", "St.", "No.",
    "vs.", "U.S.", "U.K.", "Dr.", "Mr.", "Ms.", "Mrs.", "Prof.", "Sr.", "Jr.",
    "a.k.a.", "approx.", "est.", "cf.", "al.",
]


def collapse(text):
    text = str(text or "").replace("\u2013", " - ").replace("\u2014", " - ").replace("\u2212", " - ")
    text = text.replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    text = re.sub(r"\(\s*\)", "", text)
    text = re.sub(r"\(\s*[,;:.\s-]*\s*\)", "", text)
    text = re.sub(r"\(\s+", "(", text)
    text = re.sub(r"\s+\)", ")", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    return text.strip(" -")


def first_sentence(text):
    protected = text
    for abbr in ("Inc", "Ltd", "Corp", "Co"):
        protected = re.sub(rf"\b{abbr}\.(?=\s+(?:[a-z(]|\d))", f"@@{abbr}@@", protected)
    for i, abbr in enumerate(ABBREVIATIONS):
        protected = re.sub(rf"(?<!\w){re.escape(abbr)}", f"@@ABBR{i}@@", protected)
    parts = re.split(r"(?<=[.!?])\s+", protected, maxsplit=1)
    out = parts[0] if parts else protected
    for i, abbr in enumerate(ABBREVIATIONS):
        out = out.replace(f"@@ABBR{i}@@", abbr)
    for abbr in ("Inc", "Ltd", "Corp", "Co"):
        out = out.replace(f"@@{abbr}@@", f"{abbr}.")
    return out.strip()


def finish(text):
    text = collapse(text)
    if not text:
        return ""
    text = first_sentence(text)
    text = text.strip(" \"'")
    if not text:
        return ""
    text = text[0].upper() + text[1:]
    text = re.sub(r"[.?!]+$", "", text).strip()
    if len(text) > 218:
        cut = text[:218]
        cut = cut[: cut.rfind(" ")].rstrip(" ,;:-")
        text = cut
    return text + "."


PROPER = {"Linux", "Non-Linux", "FOSS", "IDE", "ISP", "LLM", "JavaScript", "Git", "DNS", "VPN", "CI/CD", "UI", "3D", "USB", "HDR", "API", "SQL", "OS"}


def generic_label(short):
    first = short.split(" ", 1)[0]
    if first in PROPER or short.isupper():
        return short
    return short[0].lower() + short[1:]


def restore_name(desc, name):
    if desc and name and desc.lower().startswith(name.lower()):
        return name + desc[len(name):]
    return desc


def article(label):
    word = label.strip().split(" ", 1)[0]
    if not word:
        return "a"
    if word[0].lower() in "aeiou":
        return "an"
    if word.upper() in {"IDE", "ISP", "LLM", "API", "OS", "HDR", "SQL"}:
        return "an"
    return "a"


def fetch_extracts(titles):
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    missing = [t for t in titles if t and t not in cache]
    for start in range(0, len(missing), 20):
        batch = missing[start:start + 20]
        params = {
            "action": "query",
            "prop": "extracts",
            "exintro": "1",
            "explaintext": "1",
            "redirects": "1",
            "format": "json",
            "titles": "|".join(batch),
        }
        url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=25) as response:
                payload = json.load(response)
        except Exception:
            continue
        query = payload.get("query", {})
        redirects = {x["from"]: x["to"] for x in query.get("redirects", [])}
        normalized = {x["from"]: x["to"] for x in query.get("normalized", [])}
        pages = {page.get("title"): page for page in query.get("pages", {}).values()}
        for title in batch:
            final = normalized.get(title, title)
            final = redirects.get(final, final)
            page = pages.get(final) or pages.get(title)
            cache[title] = (page or {}).get("extract", "")
        CACHE.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n")
        time.sleep(0.15)
    return cache


def main():
    data = json.loads((DATA / "questions.json").read_text())
    empty = []
    for question in data["questions"]:
        for answer in question["answers"]:
            if not (answer.get("desc") or "").strip() and answer.get("wiki"):
                empty.append(answer["wiki"])
    cache = fetch_extracts(empty)

    normalized_count = 0
    filled_count = 0
    for question in data["questions"]:
        short = question["short"]
        for answer in question["answers"]:
            original = (answer.get("desc") or "").strip()
            old_labels = {short.lower(), generic_label(short).lower()}
            if original and any(original == f"{answer['name']} is {art} {label}." for label in old_labels for art in ("a", "an")):
                label = generic_label(short)
                original = f"{answer['name']} is {article(label)} {label}."
            if original:
                answer["desc"] = restore_name(finish(original), answer["name"])
                normalized_count += 1
                continue
            name = answer["name"]
            extract = cache.get(answer.get("wiki") or "", "")
            candidate = finish(extract)
            key = re.sub(r"[^a-z0-9]+", "", name.lower())
            probe = re.sub(r"[^a-z0-9]+", "", candidate.lower())
            if candidate and key and key in probe:
                answer["desc"] = restore_name(candidate, name)
            elif name == "Windows 9x":
                answer["desc"] = "Windows 9x is a family of consumer Windows operating systems with a hybrid 16-bit and 32-bit kernel."
            else:
                label = generic_label(short)
                answer["desc"] = restore_name(f"{name} is {article(label)} {label}.", name)
            filled_count += 1

    (DATA / "questions.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"normalized {normalized_count} descriptions; filled {filled_count} blanks")


if __name__ == "__main__":
    main()
