#!/usr/bin/env python3
"""Split data/questions.json into data/meta.json + data/questions/<id>/<tier>/<answer>.json."""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "questions"
DERIVED = ("tier", "points")


def slug(name):
    value = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return value or "answer"


def main():
    data = json.loads((DATA / "questions.json").read_text())
    meta = dict(data["meta"])
    tiers = meta["tiers"]
    meta["questions"] = [q["id"] for q in data["questions"]]

    if OUT.exists():
        shutil.rmtree(OUT)

    files = 0
    for question in data["questions"]:
        qdir = OUT / question["id"]
        qdir.mkdir(parents=True)
        head = {k: v for k, v in question.items() if k != "answers"}
        (qdir / "question.json").write_text(json.dumps(head, indent=2) + "\n")

        taken = set()
        for answer in question["answers"]:
            tier = tiers[str(answer["tier"])]["name"].lower()
            name = slug(answer["name"])
            if (tier, name) in taken:
                name = f"{name}-{answer['id'].rsplit('-', 1)[1]}"
            taken.add((tier, name))
            tdir = qdir / tier
            tdir.mkdir(exist_ok=True)
            body = {k: v for k, v in answer.items() if k not in DERIVED}
            (tdir / f"{name}.json").write_text(json.dumps(body, indent=2) + "\n")
            files += 1

    (DATA / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {files} answers across {len(data['questions'])} questions in {OUT}")


if __name__ == "__main__":
    main()
