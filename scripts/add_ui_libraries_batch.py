#!/usr/bin/env python3
"""Add more UI libraries, including Clay."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, rebalance_tiers, trim_desc  # noqa: E402

LIBS = [
    {"name": "Clay", "aliases": ["clay-ui", "clay ui"], "tier": 5, "desc": "Clay is a single-header C library for high-performance UI layout.", "url": "https://github.com/nicbarker/clay"},
    {"name": "JUCE", "aliases": ["juce framework"], "tier": 4, "desc": "JUCE is a C++ framework for audio applications and cross-platform GUI development.", "wiki": "JUCE", "url": "https://juce.com"},
    {"name": "CEGUI", "aliases": ["crazy eddies gui"], "tier": 5, "desc": "CEGUI is a cross-platform C++ GUI library aimed at games and custom interfaces.", "wiki": "CEGUI", "url": "https://cegui.org.uk"},
    {"name": "IUP", "aliases": [], "tier": 5, "desc": "IUP is a portable C library for building graphical user interfaces.", "wiki": "IUP (software)", "url": "https://www.tecgraf.puc-rio.br/iup/"},
    {"name": "Nana", "aliases": ["nana c++"], "tier": 6, "desc": "Nana is a C++ GUI library with a modern widget API.", "wiki": "Nana (C++ library)", "url": "https://nana.sourceforge.io"},
    {"name": "Ultimate++", "aliases": ["upp", "ultimate plus plus"], "tier": 6, "desc": "Ultimate++ is a C++ cross-platform rapid application development framework and GUI toolkit.", "wiki": "Ultimate++", "url": "https://www.ultimatepp.org"},
    {"name": "Sciter", "aliases": [], "tier": 5, "desc": "Sciter is an embeddable HTML/CSS UI engine for desktop applications.", "url": "https://sciter.com"},
    {"name": "WebUI", "aliases": ["webui c"], "tier": 6, "desc": "WebUI is a tiny C/C++ library that binds a web browser to a native application.", "url": "https://webui.me"},
    {"name": "Wt", "aliases": ["witty"], "tier": 5, "desc": "Wt is a C++ library for developing web applications with widget-based UI code.", "wiki": "Wt (web toolkit)", "url": "https://www.webtoolkit.eu/wt"},
    {"name": "FTXUI", "aliases": ["ftx ui"], "tier": 4, "desc": "FTXUI is a C++ library for building terminal user interfaces.", "url": "https://github.com/ArthurSonzogni/FTXUI"},
    {"name": "ImTui", "aliases": ["imgui tui"], "tier": 6, "desc": "ImTui is a terminal UI backend for Dear ImGui.", "url": "https://github.com/ggerganov/imtui"},
    {"name": "Turbo Vision", "aliases": ["turbovision"], "tier": 5, "desc": "Turbo Vision is a classic C++ text-mode user-interface library.", "wiki": "Turbo Vision", "url": "https://github.com/magiblot/tvision"},
    {"name": "notcurses", "aliases": ["not curses"], "tier": 4, "desc": "notcurses is a modern C library for terminal user interfaces and graphics.", "wiki": "Notcurses", "url": "https://notcurses.com"},
    {"name": "ncurses", "aliases": ["new curses"], "tier": 2, "desc": "ncurses is a classic C library for text-based terminal user interfaces.", "wiki": "Ncurses", "url": "https://invisible-island.net/ncurses/"},
    {"name": "termbox2", "aliases": ["termbox"], "tier": 6, "desc": "termbox2 is a small terminal UI library with a simple cell-based API.", "url": "https://github.com/termbox/termbox2"},
    {"name": "Newt", "aliases": ["newt library"], "tier": 6, "desc": "Newt is a C library for creating text-mode user interfaces.", "wiki": "Newt (programming library)", "url": "https://pagure.io/newt"},
    {"name": "Bubble Tea", "aliases": ["bubbletea"], "tier": 4, "desc": "Bubble Tea is a Go framework for terminal user interfaces based on The Elm Architecture.", "url": "https://github.com/charmbracelet/bubbletea"},
    {"name": "tview", "aliases": ["tview go"], "tier": 5, "desc": "tview is a Go library for rich terminal user interfaces.", "url": "https://github.com/rivo/tview"},
    {"name": "Lip Gloss", "aliases": ["lipgloss"], "tier": 5, "desc": "Lip Gloss is a Go library for styling terminal layouts and text.", "url": "https://github.com/charmbracelet/lipgloss"},
    {"name": "Textual", "aliases": ["textual python"], "tier": 4, "desc": "Textual is a Python framework for building terminal user interfaces.", "url": "https://textual.textualize.io"},
    {"name": "Rich", "aliases": ["rich python"], "tier": 4, "desc": "Rich is a Python library for rich text and beautiful formatting in the terminal.", "url": "https://rich.readthedocs.io"},
    {"name": "Urwid", "aliases": [], "tier": 4, "desc": "Urwid is a Python library for building console user interfaces.", "wiki": "Urwid", "url": "https://urwid.org"},
    {"name": "prompt_toolkit", "aliases": ["prompt toolkit"], "tier": 4, "desc": "prompt_toolkit is a Python library for interactive command lines and terminal UIs.", "wiki": "Prompt Toolkit", "url": "https://python-prompt-toolkit.readthedocs.io"},
    {"name": "Dear PyGui", "aliases": ["dearpygui"], "tier": 4, "desc": "Dear PyGui is a Python GUI framework built on Dear ImGui.", "url": "https://github.com/hoffstadt/DearPyGui"},
    {"name": "Flet", "aliases": [], "tier": 4, "desc": "Flet is a Python framework for building multi-platform user interfaces with Flutter.", "url": "https://flet.dev"},
    {"name": "NiceGUI", "aliases": ["nice gui"], "tier": 5, "desc": "NiceGUI is a Python library for building browser-based user interfaces.", "url": "https://nicegui.io"},
    {"name": "Gradio", "aliases": [], "tier": 4, "desc": "Gradio is a Python library for building web UIs for machine-learning models.", "url": "https://www.gradio.app"},
    {"name": "Streamlit", "aliases": [], "tier": 3, "desc": "Streamlit is a Python framework for turning data scripts into interactive web apps.", "wiki": "Streamlit", "url": "https://streamlit.io"},
    {"name": "Dioxus", "aliases": [], "tier": 4, "desc": "Dioxus is a Rust framework for building cross-platform user interfaces.", "url": "https://dioxuslabs.com"},
    {"name": "Leptos", "aliases": [], "tier": 4, "desc": "Leptos is a Rust web framework with fine-grained reactivity and server-side rendering.", "url": "https://leptos.dev"},
    {"name": "Yew", "aliases": ["yew rust"], "tier": 4, "desc": "Yew is a Rust framework for building client-side web applications with WebAssembly.", "url": "https://yew.rs"},
    {"name": "Tauri", "aliases": [], "tier": 3, "desc": "Tauri is a Rust framework for building desktop apps with web front ends.", "wiki": "Tauri (software framework)", "url": "https://tauri.app"},
    {"name": "Makepad", "aliases": [], "tier": 5, "desc": "Makepad is a Rust UI framework with a shader-based rendering approach.", "url": "https://makepad.dev"},
    {"name": "Wails", "aliases": [], "tier": 4, "desc": "Wails is a Go framework for building desktop applications with web front ends.", "url": "https://wails.io"},
    {"name": "Lorca", "aliases": ["lorca go"], "tier": 6, "desc": "Lorca is a Go library for building desktop apps with a local Chrome browser.", "url": "https://github.com/zserge/lorca"},
]


def main():
    data = json.loads((DATA / "questions.json").read_text())
    q = next(x for x in data["questions"] if x["id"] == "uilibrary")
    existing = {norm(a["name"]) for a in q["answers"]}
    for a in q["answers"]:
        existing.update(norm(x) for x in a.get("aliases", []))
    added = 0
    for e in LIBS:
        key = norm(e["name"])
        if key in existing:
            continue
        tier = max(1, min(6, e["tier"]))
        q["answers"].append({
            "id": "temp",
            "name": e["name"],
            "aliases": e.get("aliases", []),
            "source": "manual",
            "views": 0,
            "page_title": None,
            "desc": trim_desc(e["desc"]),
            "wiki": e.get("wiki"),
            "url": e.get("url"),
            "tier": tier,
            "trap": tier == 2,
            "points": TIER_POINTS[tier],
        })
        existing.add(key)
        added += 1
    for a in q["answers"]:
        a["grader_tier"] = a.get("tier", 4)
        a["trap"] = a.get("tier") == 2
    rebalance_tiers(q["answers"])
    for a in q["answers"]:
        if a.get("grader_tier") == 1:
            a["tier"] = 1
        elif a["tier"] == 1:
            a["tier"] = 3
        a["points"] = TIER_POINTS[a["tier"]]
        a.pop("grader_tier", None)
        a.pop("base_tier", None)
        a.pop("_rarity", None)
    q["answers"].sort(key=lambda a: (a["tier"], a["name"].lower()))
    for i, a in enumerate(q["answers"], 1):
        a["id"] = f"uilibrary-{i}"
    data["meta"]["answerCount"] = sum(len(x["answers"]) for x in data["questions"])
    (DATA / "questions.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"added {added} UI libraries; uilibrary now {len(q['answers'])} answers")
    print({t: sum(1 for a in q["answers"] if a["tier"] == t) for t in range(1, 7)})


if __name__ == "__main__":
    main()
