#!/usr/bin/env python3
"""Validate the extra-prompt editor packets before enrichment."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRADES = ROOT / "grades" / "extra"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import norm  # noqa: E402

MIN = {
    "init": 20, "pkg": 35, "editor": 40, "privacy": 25, "messaging": 30,
    "desktop": 45, "game": 45, "news": 30, "webserver": 25, "uilibrary": 30,
    "gitserver": 20, "social": 35, "jsframework": 30, "jslibrary": 30,
    "protocol": 25, "cpu": 25, "belllabs": 30, "org": 30, "selfhosted": 40,
    "vuln": 30, "cybercrime": 25,
}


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
        ans = data.get("answers") or []
        found[cat] = data
        tiers = Counter()
        names = {}
        for a in ans:
            name = str(a.get("name") or "").strip()
            if not name:
                errors.append(f"{cat}: empty answer name")
                continue
            key = norm(name)
            if key in names:
                errors.append(f"{cat}: duplicate name {name!r} (also {names[key]!r})")
            names[key] = name
            try:
                tier = int(a.get("tier"))
            except Exception:
                tier = 0
            if tier not in range(1, 7):
                errors.append(f"{cat}/{name}: bad tier {a.get('tier')!r}")
            tiers[tier] += 1
            for alias in a.get("aliases") or []:
                ak = norm(alias)
                if ak in names and names[ak] != name:
                    errors.append(f"{cat}: alias collision {alias!r} -> {names[ak]!r} and {name!r}")
                names.setdefault(ak, name)
        minimum = MIN.get(cat, 0)
        status = "OK" if len(ans) >= minimum else f"LOW (need {minimum})"
        print(f"{cat:14} {len(ans):3} answers  {status:4}  tiers {dict(sorted(tiers.items()))}")
        if len(ans) < minimum:
            errors.append(f"{cat}: only {len(ans)} answers, need {minimum}")

    missing = sorted(set(MIN) - set(found))
    for cat in missing:
        errors.append(f"missing category: {cat}")
    print(f"\n{len(found)}/{len(MIN)} categories present")
    if errors:
        print("\nISSUES:")
        for e in errors[:80]:
            print(" -", e)
        raise SystemExit(1)
    print("OK")


if __name__ == "__main__":
    main()
