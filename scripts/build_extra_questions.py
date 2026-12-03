#!/usr/bin/env python3
"""Turn the extra editor packets into data/extra_questions.json."""
import json
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, rebalance_tiers, trim_desc  # noqa: E402

ORDER = [
    "init", "pkg", "editor", "privacy", "messaging", "desktop", "game",
    "news", "webserver", "uilibrary", "gitserver", "social", "jsframework",
    "jslibrary", "protocol", "cpu", "belllabs", "org", "selfhosted", "vuln",
    "cybercrime",
]

META = {
    "init": ("Name an init service", "Init service"),
    "pkg": ("Name a package manager", "Package manager"),
    "editor": ("Name a text editor", "Text editor"),
    "privacy": ("Name a privacy frontend", "Privacy frontend"),
    "messaging": ("Name a FOSS messaging app", "FOSS messaging app"),
    "desktop": ("Name a desktop environment or window manager", "Desktop/WM"),
    "game": ("Name an open-source game", "Open-source game"),
    "news": ("Name a tech news outlet", "Tech news outlet"),
    "webserver": ("Name a web server", "Web server"),
    "uilibrary": ("Name a UI library", "UI library"),
    "gitserver": ("Name a Git server or hosting service", "Git server"),
    "social": ("Name a social media app", "Social media app"),
    "jsframework": ("Name a JavaScript framework", "JavaScript framework"),
    "jslibrary": ("Name a JavaScript library", "JavaScript library"),
    "protocol": ("Name a file transfer protocol", "File transfer protocol"),
    "cpu": ("Name a CPU architecture", "CPU architecture"),
    "belllabs": ("Name something made at Bell Labs", "Bell Labs invention"),
    "org": ("Name an open-source organization", "Open-source organization"),
    "selfhosted": ("Name a self-hosted content app", "Self-hosted content app"),
    "vuln": ("Name a cybersecurity vulnerability", "Cybersecurity vulnerability"),
    "cybercrime": ("Name a cybercrime group", "Cybercrime group"),
}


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
    src = DATA / "extra_enriched.json"
    if src.exists():
        raw = json.loads(src.read_text())
    else:
        print("warning: data/extra_enriched.json missing; building with no pageviews")
        cats = []
        for path in sorted((ROOT / "grades" / "extra").glob("out-*.json")):
            try:
                data = json.loads(path.read_text())
            except Exception:
                continue
            for a in data.get("answers", []):
                a.setdefault("views", 0)
                a.setdefault("page_title", None)
            cats.append(data)
        raw = {"categories": cats}
    by_cat = {c["category"]: c for c in raw.get("categories", []) if c.get("category")}

    questions = []
    total = 0
    for cat in ORDER:
        if cat not in by_cat:
            print(f"warning: missing category {cat}")
            continue
        packet = by_cat[cat]
        prompt, short = META.get(cat, (packet.get("prompt"), packet.get("short") or cat))

        # Deduplicate by canonical name, merging aliases and missing metadata.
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
                if (a.get("views") or 0) > (existing.get("views") or 0):
                    existing["views"] = a["views"]
                continue
            wiki = (a.get("wiki") or "").strip().replace("_", " ")
            url = (a.get("url") or "").strip()
            if "wikipedia.org/wiki/" in wiki:
                wiki = unquote(wiki.split("/wiki/", 1)[1]).split("#")[0].replace("_", " ")
            if wiki.startswith("http"):
                url = url or wiki
                wiki = ""
            try:
                tier = int(a.get("tier") or 4)
            except Exception:
                tier = 4
            tier = max(1, min(6, tier))
            item = {
                "name": name,
                "aliases": clean_list(a.get("aliases")),
                "tier": tier,
                "grader_tier": tier,
                "trap": tier == 2,
                "desc": trim_desc(a.get("desc") or ""),
                "wiki": wiki or None,
                "url": url or None,
                "views": int(a.get("views") or 0),
                "page_title": a.get("page_title"),
                "source": "extra pack",
            }
            seen[key] = item
            items.append(item)

        if not items:
            print(f"warning: {cat} has no valid answers; skipping")
            continue

        # Resolve alias collisions against canonical names and other aliases.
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
                    if (it.get("views") or 0) > (owner.get("views") or 0):
                        owner["aliases"] = [x for x in owner["aliases"] if norm(x) != key]
                        alias_owner[key] = it
                    else:
                        continue
                alias_owner[key] = it
                kept.append(alias)
            it["aliases"] = kept

        # Rebalance like the core packs: pageviews are the signal, the editorial
        # tier breaks ties. Traps stay at Too Clever.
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

        questions.append({
            "id": cat,
            "prompt": prompt,
            "short": short,
            "answers": items,
            "invalid": invalid,
        })
        total += len(items)
        counts = {t: sum(1 for x in items if x["tier"] == t) for t in TIER_POINTS}
        print(f"{cat:14} {len(items):3} answers  tiers {counts}")

    out = {
        "meta": {
            "answerCount": total,
            "promptCount": len(questions),
            "source": "extra prompt packs",
        },
        "questions": questions,
    }
    (DATA / "extra_questions.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote data/extra_questions.json with {total} answers in {len(questions)} prompts")


if __name__ == "__main__":
    main()
