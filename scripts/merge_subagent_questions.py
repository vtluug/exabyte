#!/usr/bin/env python3
"""Merge subagent question fragments into the main dataset."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from add_question_common import add_question  # noqa: E402


def main():
    paths = sorted((ROOT / "data" / "additions").glob("questions_agent*.json"))
    if not paths:
        raise SystemExit("no question fragments found")
    seen = set()
    total = 0
    for path in paths:
        payload = json.loads(path.read_text())
        for question in payload.get("questions", []):
            qid = question.get("id", "").strip()
            if not qid or qid in seen:
                print(f"{path.name}: skip duplicate or empty id {qid!r}")
                continue
            seen.add(qid)
            entries = question.get("answers") or []
            if not entries:
                print(f"{path.name}/{qid}: no answers")
                continue
            add_question(
                qid,
                question.get("prompt", ""),
                question.get("short", ""),
                entries,
                question.get("invalid", []),
            )
            total += len(entries)
    print(f"merged {len(seen)} questions, {total} candidate answers")


if __name__ == "__main__":
    main()
