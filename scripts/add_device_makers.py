#!/usr/bin/env python3
"""Add device makers and reword the hardware prompt."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from add_options_common import add_entries  # noqa: E402

DEVICE_MAKERS = [
    {"name": "Tinno", "aliases": ["Tinno Mobile"], "tier": 5, "desc": "Tinno Mobile is a Chinese ODM that designs and manufactures smartphones for other brands."},
    {"name": "BOE", "aliases": ["BOE Technology"], "tier": 4, "desc": "BOE Technology is a Chinese manufacturer of display panels and display devices."},
    {"name": "Lightcomm", "aliases": ["Lightcomm Technology"], "tier": 5, "desc": "Lightcomm Technology is a Chinese manufacturer of set-top boxes, smart devices, and consumer electronics."},
    {"name": "Compal Electronics", "aliases": ["Compal"], "tier": 5, "desc": "Compal Electronics is a Taiwanese ODM that builds laptops, tablets, and other devices."},
    {"name": "Quanta Computer", "aliases": ["Quanta"], "tier": 5, "desc": "Quanta Computer is a Taiwanese ODM that builds laptops, servers, and consumer devices."},
    {"name": "Wistron", "aliases": ["Wistron Corporation"], "tier": 5, "desc": "Wistron is a Taiwanese ODM that manufactures computers, servers, and mobile devices."},
    {"name": "Wingtech", "aliases": ["Wingtech Technology"], "tier": 5, "desc": "Wingtech is a Chinese ODM and semiconductor company that builds smartphones and other devices."},
    {"name": "Huaqin", "aliases": ["Huaqin Technology"], "tier": 6, "desc": "Huaqin is a Chinese ODM that designs and manufactures smartphones, tablets, and IoT devices."},
    {"name": "Longcheer", "aliases": ["Longcheer Technology"], "tier": 6, "desc": "Longcheer is a Chinese ODM that designs and manufactures mobile devices."},
    {"name": "FIH Mobile", "aliases": ["FIH"], "tier": 5, "desc": "FIH Mobile is a Foxconn subsidiary that manufactures mobile devices for other brands."},
]


def main():
    add_entries("hardware", DEVICE_MAKERS)
    path = ROOT / "data" / "questions.json"
    data = json.loads(path.read_text())
    q = next(x for x in data["questions"] if x["id"] == "hardware")
    q["prompt"] = "Name a device manufacturer"
    q["short"] = "Device manufacturer"
    for rule in q.get("invalid", []):
        rule["message"] = "That is not a device manufacturer."
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(q["prompt"], len(q["answers"]))


if __name__ == "__main__":
    main()
