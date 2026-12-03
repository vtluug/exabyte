#!/usr/bin/env python3
"""Sanity checks for the generated game data."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_questions import TIER_POINTS, norm  # noqa: E402


def main():
    data = json.loads((ROOT / "data" / "questions.json").read_text())
    errors = []
    if len(data.get("questions", [])) < 7:
        errors.append(f"expected at least 7 questions, got {len(data.get('questions', []))}")
    total = 0
    for q in data["questions"]:
        ids = set()
        keys = {}
        tiers = Counter()
        for a in q["answers"]:
            total += 1
            if a["id"] in ids:
                errors.append(f"{q['id']}: duplicate id {a['id']}")
            ids.add(a["id"])
            if a["tier"] not in TIER_POINTS:
                errors.append(f"{q['id']}/{a['name']}: bad tier {a['tier']}")
            elif a["points"] != TIER_POINTS[a["tier"]]:
                errors.append(f"{q['id']}/{a['name']}: points {a['points']} != {TIER_POINTS[a['tier']]}")
            tiers[a["tier"]] += 1
            for v in [a["name"]] + a.get("aliases", []):
                k = norm(v)
                if k in keys and keys[k] != a["name"]:
                    errors.append(f"{q['id']}: alias collision {v!r} -> {keys[k]!r} and {a['name']!r}")
                keys.setdefault(k, a["name"])
        for rule in q.get("invalid", []):
            for m in rule.get("match", []):
                if norm(m) in keys:
                    errors.append(f"{q['id']}: invalid rule {m!r} shadows valid answer {keys[norm(m)]!r}")
        print(f"{q['id']:10} {len(q['answers']):4}  {dict(sorted(tiers.items()))}  invalid rules {len(q.get('invalid', []))}")
    if total != data.get("meta", {}).get("answerCount"):
        errors.append(f"meta.answerCount {data['meta'].get('answerCount')} != actual {total}")
    print(f"total {total} answers")
    if errors:
        print("\nERRORS:")
        for e in errors[:60]:
            print(" -", e)
        raise SystemExit(1)
    print("OK")


if __name__ == "__main__":
    main()
