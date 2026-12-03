#!/usr/bin/env python3
"""Merge curated deep-cut answers into the existing prompt pool."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, rebalance_tiers, trim_desc  # noqa: E402


def load_cuts():
    merged = {}
    for name in ("deepcuts-core.json", "deepcuts-extra.json", "deepcuts-more.json", "deepcuts-thin.json", "deepcuts-thin2.json"):
        path = DATA / name
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        for cat, items in data.items():
            merged.setdefault(cat, []).extend(items)
    return merged


def main():
    data = json.loads((DATA / "questions.json").read_text())
    cuts = load_cuts()
    qmap = {q["id"]: q for q in data["questions"]}
    total_added = 0

    for cat, new_items in cuts.items():
        q = qmap.get(cat)
        if not q:
            print(f"warning: unknown category {cat}")
            continue
        existing_keys = set()
        for a in q["answers"]:
            for v in [a["name"]] + a.get("aliases", []):
                existing_keys.add(norm(v))

        added = 0
        for e in new_items:
            name = str(e.get("name") or "").strip()
            if not name:
                continue
            key = norm(name)
            if key in existing_keys:
                continue
            aliases = []
            for alias in e.get("aliases") or []:
                alias = str(alias).strip()
                if alias and norm(alias) not in existing_keys and alias.lower() != name.lower():
                    aliases.append(alias)
                    existing_keys.add(norm(alias))
            existing_keys.add(key)
            tier = max(1, min(6, int(e.get("tier") or 6)))
            q["answers"].append({
                "id": f"{cat}-deep-{added + 1}",
                "name": name,
                "aliases": aliases,
                "source": "deep cut",
                "views": 0,
                "page_title": None,
                "desc": trim_desc(e.get("desc") or ""),
                "wiki": e.get("wiki") or None,
                "url": e.get("url") or None,
                "tier": tier,
                "grader_tier": tier,
                "trap": tier == 2,
                "points": TIER_POINTS[tier],
            })
            added += 1

        if not added:
            print(f"{cat:14} no additions (already present)")
            continue

        # Rebalance the whole category so deep cuts do not simply inflate the
        # 100-point tier. Existing tiers are used as the editorial signal.
        for a in q["answers"]:
            if "grader_tier" not in a:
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

        # Clean aliases that now duplicate another canonical name.
        canonical = {norm(a["name"]): a for a in q["answers"]}
        for a in q["answers"]:
            kept = []
            for alias in a.get("aliases", []):
                k = norm(alias)
                if not k or k == norm(a["name"]):
                    continue
                other = canonical.get(k)
                if other is not None and other is not a:
                    continue
                kept.append(alias)
            a["aliases"] = kept

        q["answers"].sort(key=lambda a: (a["tier"], a["name"].lower()))
        for i, a in enumerate(q["answers"], 1):
            a["id"] = f"{cat}-{i}"
        counts = {t: sum(1 for a in q["answers"] if a["tier"] == t) for t in TIER_POINTS}
        print(f"{cat:14} +{added:2}  now {len(q['answers']):3}  tiers {counts}")
        total_added += added

    data["meta"]["answerCount"] = sum(len(q["answers"]) for q in data["questions"])
    data["meta"]["promptCount"] = len(data["questions"])
    (DATA / "questions.json").write_text(json.dumps(data, indent=2) + "\n")
    print(f"added {total_added} deep cuts; wrote {data['meta']['answerCount']} answers in {data['meta']['promptCount']} prompts")


if __name__ == "__main__":
    main()
