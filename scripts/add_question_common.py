#!/usr/bin/env python3
"""Shared helper for adding a complete prompt."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, trim_desc  # noqa: E402


def add_question(qid, prompt, short, entries, invalid=None, extra=None):
    data = json.loads((DATA / "questions.json").read_text())
    if any(q["id"] == qid for q in data["questions"]):
        print(f"{qid}: already exists, skipped")
        return

    keys = set()
    answers = []
    for e in entries:
        name = e["name"].strip()
        key = norm(name)
        if not key or key in keys:
            continue
        aliases = []
        for alias in e.get("aliases", []):
            k = norm(alias)
            if not k or k == key or k in keys:
                continue
            aliases.append(alias)
        tier = max(1, min(6, e.get("tier", 4)))
        answers.append({
            "name": name,
            "aliases": aliases,
            "tier": tier,
            "trap": bool(e.get("trap", False)),
            "desc": trim_desc(e.get("desc", "")),
            "wiki": e.get("wiki"),
            "url": e.get("url"),
            "views": 0,
            "page_title": None,
            "source": "questions.txt pack",
            "points": TIER_POINTS[tier],
            "manual_tier": True,
        })
        keys.add(key)
        keys.update(norm(x) for x in aliases)

    answers.sort(key=lambda a: (a["tier"], a["name"].lower()))
    for i, a in enumerate(answers, 1):
        a["id"] = f"{qid}-{i}"

    kept_invalid = []
    for rule in invalid or []:
        match = [m for m in rule.get("match", []) if norm(m) not in keys]
        if match:
            kept_invalid.append({"match": match, "message": rule.get("message", "That does not count for this prompt.")})

    question = {
        "id": qid,
        "prompt": prompt,
        "short": short,
        "answers": answers,
        "invalid": kept_invalid,
    }
    if extra:
        question.update(extra)
    data["questions"].append(question)
    data["meta"]["answerCount"] = sum(len(q["answers"]) for q in data["questions"])
    data["meta"]["promptCount"] = len(data["questions"])
    (DATA / "questions.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"{qid}: {len(answers)} answers, {data['meta']['promptCount']} prompts, {data['meta']['answerCount']} total")
