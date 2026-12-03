#!/usr/bin/env python3
"""Split the candidate set into six compact editorial-grading packets."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
GRADES = ROOT / "grades"
GRADES.mkdir(exist_ok=True)


def compact(q):
    return {
        "category": q["id"],
        "prompt": q["prompt"],
        "items": [
            {
                "id": a["id"],
                "name": a["name"],
                "views": a.get("views") or 0,
                "tier": a.get("tier"),
                "desc": (a.get("desc") or "")[:220],
            }
            for a in q["answers"]
        ],
    }


def initial(name):
    s = name.strip().upper()
    return s[0] if s and s[0].isalpha() else "A"


def main():
    data = json.loads((DATA / "questions.json").read_text())
    by_id = {q["id"]: compact(q) for q in data["questions"]}

    def split(cat, keep):
        src = by_id[cat]
        return {
            "category": src["category"],
            "prompt": src["prompt"],
            "items": [x for x in src["items"] if keep(initial(x["name"]))],
        }

    packets = {
        "a1": [by_id["distro"], by_id["browser"]],
        "a2": [split("language", lambda c: c <= "L")],
        "a3": [split("language", lambda c: c > "L")],
        "a4": [split("os", lambda c: c <= "M")],
        "a5": [split("os", lambda c: c > "M"), by_id["hosting"]],
        "a6": [by_id["hardware"], by_id["kernel"]],
    }
    for name, cats in packets.items():
        path = GRADES / f"input-{name}.json"
        path.write_text(json.dumps({"task": name, "categories": cats}, indent=2) + "\n")
        print(name, [(c["category"], len(c["items"])) for c in cats], path.name)


if __name__ == "__main__":
    main()
