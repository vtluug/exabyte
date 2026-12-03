#!/usr/bin/env python3
"""Shared helper for adding curated answer options to a prompt."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, trim_desc  # noqa: E402


def add_entries(category, entries, source="options expansion"):
    data = json.loads((DATA / "questions.json").read_text())
    q = next(x for x in data["questions"] if x["id"] == category)
    keys = set()
    for a in q["answers"]:
        keys.add(norm(a["name"]))
        keys.update(norm(x) for x in a.get("aliases", []))

    added = 0
    for e in entries:
        name = e["name"].strip()
        key = norm(name)
        if key in keys:
            continue
        aliases = []
        for alias in e.get("aliases", []):
            alias = alias.strip()
            if not alias or norm(alias) in keys or norm(alias) == key:
                continue
            aliases.append(alias)
        tier = max(1, min(6, e.get("tier", 4)))
        q["answers"].append({
            "name": name,
            "aliases": aliases,
            "tier": tier,
            "trap": bool(e.get("trap", False)),
            "desc": trim_desc(e.get("desc", "")),
            "wiki": e.get("wiki"),
            "url": e.get("url"),
            "views": 0,
            "page_title": None,
            "source": source,
            "points": TIER_POINTS[tier],
            "manual_tier": True,
        })
        keys.add(key)
        keys.update(norm(x) for x in aliases)
        added += 1

    q["answers"].sort(key=lambda a: (a["tier"], a["name"].lower()))
    for i, a in enumerate(q["answers"], 1):
        a["id"] = f"{category}-{i}"

    data["meta"]["answerCount"] = sum(len(x["answers"]) for x in data["questions"])
    (DATA / "questions.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    )
    print(f"{category}: added {added}, now {len(q['answers'])} answers")
    print({t: sum(1 for a in q["answers"] if a["tier"] == t) for t in range(1, 7)})
