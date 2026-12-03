#!/usr/bin/env python3
"""Build data/new_questions.json from the six new prompt packets."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, rebalance_tiers, trim_desc  # noqa: E402

ORDER = [
    ("filesystem", "Name a filesystem", "Filesystem"),
    ("bootloader", "Name a bootloader", "Bootloader"),
    ("terminal", "Name a terminal emulator", "Terminal emulator"),
    ("wayland", "Name a Wayland compositor", "Wayland compositor"),
    ("statichost", "Name a static site host", "Static site host"),
    ("shell", "Name a Linux shell", "Linux shell"),
]


def clean_list(value):
    if not value:
        return []
    if isinstance(value, str):
        value = [value]
    out = []
    for x in value:
        x = str(x).strip()
        if x and x.lower() not in {y.lower() for y in out}:
            out.append(x)
    return out


def main():
    raw = {}
    for path in sorted((ROOT / "grades" / "new").glob("out-*.json")):
        try:
            packet = json.loads(path.read_text())
        except Exception as e:
            print(f"skip {path.name}: {e}")
            continue
        if packet.get("category"):
            raw[packet["category"]] = packet

    questions = []
    total = 0
    for cat, prompt, short in ORDER:
        packet = raw.get(cat)
        if not packet:
            print(f"warning: missing {cat}")
            continue
        items = []
        seen = {}
        for a in packet.get("answers", []):
            name = str(a.get("name") or "").strip()
            if not name:
                continue
            key = norm(name)
            if key in seen:
                existing = seen[key]
                existing["aliases"] = clean_list(existing.get("aliases") + clean_list(a.get("aliases")))
                if not existing.get("desc") and a.get("desc"):
                    existing["desc"] = a["desc"]
                if not existing.get("wiki") and a.get("wiki"):
                    existing["wiki"] = a["wiki"]
                if not existing.get("url") and a.get("url"):
                    existing["url"] = a["url"]
                continue
            tier = max(1, min(6, int(a.get("tier") or 4)))
            item = {
                "name": name,
                "aliases": clean_list(a.get("aliases")),
                "tier": tier,
                "grader_tier": tier,
                "trap": tier == 2,
                "desc": trim_desc(a.get("desc") or ""),
                "wiki": (a.get("wiki") or None),
                "url": (a.get("url") or None),
                "views": 0,
                "page_title": None,
                "source": "new pack",
            }
            seen[key] = item
            items.append(item)

        if not items:
            print(f"warning: {cat} has no answers")
            continue

        canonical = {norm(it["name"]): it for it in items}
        alias_owner = {}
        for it in items:
            kept = []
            for alias in it["aliases"]:
                key = norm(alias)
                if not key or key == norm(it["name"]):
                    continue
                other = canonical.get(key)
                if other is not None and other is not it:
                    continue
                owner = alias_owner.get(key)
                if owner is not None and owner is not it:
                    continue
                alias_owner[key] = it
                kept.append(alias)
            it["aliases"] = kept

        rebalance_tiers(items)
        for it in items:
            if it.get("grader_tier") == 1:
                it["tier"] = 1
            elif it["tier"] == 1:
                it["tier"] = 3
            it["points"] = TIER_POINTS[it["tier"]]
            it.pop("grader_tier", None)
            it.pop("_rarity", None)

        items.sort(key=lambda x: (x["tier"], x["name"].lower()))
        for i, it in enumerate(items, 1):
            it["id"] = f"{cat}-{i}"

        valid_keys = {norm(v) for it in items for v in [it["name"]] + it.get("aliases", [])}
        invalid = []
        seen_invalid = set()
        for rule in packet.get("invalid", []):
            kept = []
            for m in rule.get("match", []):
                key = norm(m)
                if not key or key in valid_keys or key in seen_invalid:
                    continue
                seen_invalid.add(key)
                kept.append(m)
            if kept:
                invalid.append({"match": kept, "message": rule.get("message") or "That does not count for this prompt."})

        questions.append({"id": cat, "prompt": prompt, "short": short, "answers": items, "invalid": invalid})
        total += len(items)
        counts = {t: sum(1 for x in items if x["tier"] == t) for t in TIER_POINTS}
        print(f"{cat:12} {len(items):3} answers  tiers {counts}")

    out = {"meta": {"answerCount": total, "promptCount": len(questions), "source": "new prompt packs"}, "questions": questions}
    (DATA / "new_questions.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote data/new_questions.json with {total} answers in {len(questions)} prompts")


if __name__ == "__main__":
    main()
