#!/usr/bin/env python3
"""Replace hinty invalid-answer messages with neutral category feedback."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

MESSAGES = {
    "browser": "That is not a web browser.",
    "language": "That is not a programming language.",
    "distro": "That is not a Linux distribution.",
    "kernel": "That is not a kernel.",
    "os": "That is not a non-Linux-based operating system.",
    "hardware": "That is not a computer hardware manufacturer.",
    "hosting": "That is not a web hosting provider.",
    "init": "That is not an init service.",
    "pkg": "That is not a package manager.",
    "editor": "That is not a text editor.",
    "privacy": "That is not a privacy frontend.",
    "messaging": "That is not a FOSS messaging app.",
    "desktop": "That is not a desktop environment or window manager.",
    "game": "That is not an open-source game.",
    "news": "That is not a tech news outlet.",
    "webserver": "That is not a web server.",
    "uilibrary": "That is not a UI library.",
    "gitserver": "That is not a Git server or hosting service.",
    "social": "That is not a social media app.",
    "jsframework": "That is not a JavaScript framework.",
    "jslibrary": "That is not a JavaScript library.",
    "protocol": "That is not a file transfer protocol.",
    "cpu": "That is not a CPU architecture.",
    "belllabs": "That is not something made at Bell Labs.",
    "org": "That is not an open-source organization.",
    "selfhosted": "That is not a self-hosted content app.",
    "vuln": "That is not a cybersecurity vulnerability.",
    "cybercrime": "That is not a cybercrime group.",
    "filesystem": "That is not a filesystem.",
    "bootloader": "That is not a bootloader.",
    "terminal": "That is not a terminal emulator.",
    "wayland": "That is not a Wayland compositor.",
    "statichost": "That is not a static site host.",
    "shell": "That is not a Linux shell.",
}


def main():
    path = DATA / "questions.json"
    data = json.loads(path.read_text())
    changed = 0
    for q in data["questions"]:
        message = MESSAGES.get(q["id"], "That is not a valid answer for this prompt.")
        for rule in q.get("invalid", []):
            if rule.get("message") != message:
                rule["message"] = message
                changed += 1
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(f"neutralised {changed} invalid-answer messages")


if __name__ == "__main__":
    main()
