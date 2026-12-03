#!/usr/bin/env python3
"""Check the six new prompt packets before building."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRADES = ROOT / "grades" / "new"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import norm  # noqa: E402

MIN = {"filesystem": 25, "bootloader": 20, "terminal": 25, "wayland": 20, "statichost": 18, "shell": 20}


def main():
    found = {}
    errors = []
    for path in sorted(GRADES.glob("out-*.json")):
        try:
            data = json.loads(path.read_text())
        except Exception as e:
            errors.append(f"{path.name}: invalid JSON: {e}")
            continue
        cat = data.get("category")
        if not cat:
            errors.append(f"{path.name}: missing category")
            continue
        found[cat] = data
        names = {}
        tiers = Counter()
        for a in data.get("answers", []):
            name = str(a.get("name") or "").strip()
            if not name:
                errors.append(f"{cat}: empty name")
                continue
            key = norm(name)
            if key in names:
                errors.append(f"{cat}: duplicate name {name!r}")
            names[key] = name
            try:
                tier = int(a.get("tier"))
            except Exception:
                tier = 0
            if tier not in range(1, 7):
                errors.append(f"{cat}/{name}: bad tier")
            tiers[tier] += 1
            for alias in a.get("aliases") or []:
                ak = norm(alias)
                if ak in names and names[ak] != name:
                    errors.append(f"{cat}: alias collision {alias!r}")
                names.setdefault(ak, name)
        minimum = MIN.get(cat, 0)
        print(f"{cat:12} {len(data.get('answers', [])):3} answers  {'OK' if len(data.get('answers', [])) >= minimum else 'LOW'}  tiers {dict(sorted(tiers.items()))}")
        if len(data.get("answers", [])) < minimum:
            errors.append(f"{cat}: need {minimum}")
    for cat in sorted(set(MIN) - set(found)):
        errors.append(f"missing {cat}")
    print(f"{len(found)}/{len(MIN)} categories present")
    if errors:
        print("\n".join(" - " + e for e in errors[:60]))
        raise SystemExit(1)
    print("OK")


if __name__ == "__main__":
    main()
