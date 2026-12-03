#!/usr/bin/env python3
"""Append the six new prompt packs to the live game data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def main():
    live = json.loads((DATA / "questions.json").read_text())
    new = json.loads((DATA / "new_questions.json").read_text())
    existing = {q["id"] for q in live["questions"]}
    added = 0
    for q in new.get("questions", []):
        if q["id"] in existing:
            print(f"skip existing category {q['id']}")
            continue
        live["questions"].append(q)
        existing.add(q["id"])
        added += 1

    for q in live["questions"]:
        q["answers"].sort(key=lambda a: (a["tier"], a["name"].lower()))
        for i, a in enumerate(q["answers"], 1):
            a["id"] = f"{q['id']}-{i}"

    live["meta"]["answerCount"] = sum(len(q["answers"]) for q in live["questions"])
    live["meta"]["promptCount"] = len(live["questions"])
    (DATA / "questions.json").write_text(json.dumps(live, indent=2) + "\n")
    print(f"added {added} prompts; now {live['meta']['answerCount']} answers in {live['meta']['promptCount']} prompts")


if __name__ == "__main__":
    main()
