#!/usr/bin/env python3
"""Merge subagent answer fragments into the main dataset."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from add_options_common import add_entries  # noqa: E402


def main():
    paths = sorted((ROOT / "data" / "additions").glob("agent*.json"))
    if not paths:
        raise SystemExit("no agent fragments found")
    data = json.loads((ROOT / "data" / "questions.json").read_text())
    valid_ids = {q["id"] for q in data["questions"]}
    total = 0
    skipped = []
    for path in paths:
        payload = json.loads(path.read_text())
        categories = payload.get("categories", {})
        for qid, entries in categories.items():
            if qid not in valid_ids:
                skipped.append(f"{path.name}: unknown category {qid}")
                continue
            clean = []
            for entry in entries:
                name = str(entry.get("name") or "").strip()
                if not name:
                    continue
                if not entry.get("url") and not entry.get("wiki"):
                    skipped.append(f"{path.name}/{qid}: no source for {name}")
                    continue
                clean.append(entry)
            if not clean:
                print(f"{path.name}/{qid}: nothing to add")
                continue
            before = json.loads((ROOT / "data" / "questions.json").read_text())
            before_count = next(len(q["answers"]) for q in before["questions"] if q["id"] == qid)
            add_entries(qid, clean, source="subagent expansion")
            after = json.loads((ROOT / "data" / "questions.json").read_text())
            after_count = next(len(q["answers"]) for q in after["questions"] if q["id"] == qid)
            added = after_count - before_count
            total += added
            print(f"{path.name}/{qid}: {added} added")
    print(f"total added: {total}")
    if skipped:
        print("skipped:")
        for item in skipped[:80]:
            print(" -", item)


if __name__ == "__main__":
    main()
