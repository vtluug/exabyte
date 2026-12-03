#!/usr/bin/env python3
"""Add Antimatter Dimensions and MicroEMACS."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, rebalance_tiers, trim_desc  # noqa: E402

ADD = {
    "game": [
        {"name": "Antimatter Dimensions", "aliases": ["Antimatter", "AD"], "tier": 4,
         "desc": "Antimatter Dimensions is an open-source incremental game about producing antimatter and unlocking dimensions.",
         "wiki": None, "url": "https://ivark.github.io/"},
    ],
    "org": [
        {"name": "suckless", "aliases": ["suckless.org"], "tier": 3,
         "desc": "suckless is a community of programmers focused on simple, minimalist software such as dwm, dmenu, and st.",
         "wiki": None, "url": "https://suckless.org"},
    ],
    "editor": [
        {"name": "MicroEMACS", "aliases": ["Micro Emacs", "uemacs"], "tier": 4,
         "desc": "MicroEMACS is a small, portable Emacs-like text editor.",
         "wiki": "MicroEMACS", "url": "https://en.wikipedia.org/wiki/MicroEMACS"},
        {"name": "vis", "aliases": ["vis editor"], "tier": 4,
         "desc": "vis is a vi-like text editor with structural regular expressions and multiple cursors.",
         "wiki": "Vis (text editor)", "url": "https://github.com/martanne/vis"},
    ],
}


def main():
    data = json.loads((DATA / "questions.json").read_text())
    for cat, entries in ADD.items():
        q = next(x for x in data["questions"] if x["id"] == cat)
        existing = {norm(a["name"]) for a in q["answers"]}
        for a in q["answers"]:
            existing.update(norm(x) for x in a.get("aliases", []))
        added = 0
        for e in entries:
            key = norm(e["name"])
            if key in existing:
                continue
            tier = max(1, min(6, e["tier"]))
            q["answers"].append({
                "id": "temp",
                "name": e["name"],
                "aliases": e.get("aliases", []),
                "source": "manual",
                "views": 0,
                "page_title": None,
                "desc": trim_desc(e["desc"]),
                "wiki": e.get("wiki"),
                "url": e.get("url"),
                "tier": tier,
                "trap": tier == 2,
                "points": TIER_POINTS[tier],
            })
            existing.add(key)
            added += 1
        for a in q["answers"]:
            a["grader_tier"] = a.get("tier", 4)
            a["trap"] = a.get("tier") == 2
        rebalance_tiers(q["answers"])
        for a in q["answers"]:
            if a.get("grader_tier") == 1:
                a["tier"] = 1
            elif a["tier"] == 1:
                a["tier"] = 3
            a["points"] = TIER_POINTS[a["tier"]]
            a.pop("grader_tier", None)
            a.pop("base_tier", None)
            a.pop("_rarity", None)
        q["answers"].sort(key=lambda a: (a["tier"], a["name"].lower()))
        for i, a in enumerate(q["answers"], 1):
            a["id"] = f"{cat}-{i}"
        print(f"{cat}: added {added}, now {len(q['answers'])}")
    data["meta"]["answerCount"] = sum(len(x["answers"]) for x in data["questions"])
    (DATA / "questions.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print("total", data["meta"]["answerCount"])


if __name__ == "__main__":
    main()
