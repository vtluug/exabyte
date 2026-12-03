#!/usr/bin/env python3
"""Add a batch of JavaScript libraries, including reveal.js."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, rebalance_tiers, trim_desc  # noqa: E402

LIBS = [
    {"name": "reveal.js", "aliases": ["reveal", "revealjs", "reveal js"], "tier": 3, "desc": "reveal.js is an open-source HTML presentation framework for building slide decks in the browser.", "wiki": "Reveal.js", "url": "https://revealjs.com"},
    {"name": "htmx", "aliases": ["htmx"], "tier": 2, "desc": "htmx is a small JavaScript library that lets HTML attributes issue AJAX requests and swap page fragments.", "wiki": "Htmx", "url": "https://htmx.org"},
    {"name": "Redux", "aliases": ["reduxjs"], "tier": 2, "desc": "Redux is a predictable state container for JavaScript apps, commonly used with React.", "wiki": "Redux (JavaScript library)", "url": "https://redux.js.org"},
    {"name": "Zustand", "aliases": [], "tier": 3, "desc": "Zustand is a small, fast state-management library for React and vanilla JavaScript.", "url": "https://zustand-demo.pmnd.rs"},
    {"name": "MobX", "aliases": ["mob x"], "tier": 3, "desc": "MobX is a reactive state-management library for JavaScript applications.", "wiki": "MobX", "url": "https://mobx.js.org"},
    {"name": "TanStack Query", "aliases": ["react query", "react-query"], "tier": 3, "desc": "TanStack Query is a data-fetching and server-state library for JavaScript frameworks.", "url": "https://tanstack.com/query"},
    {"name": "SWR", "aliases": [], "tier": 3, "desc": "SWR is a React data-fetching library built around stale-while-revalidate caching.", "url": "https://swr.vercel.app"},
    {"name": "Apollo Client", "aliases": ["apollo graphql"], "tier": 3, "desc": "Apollo Client is a GraphQL client and state-management library for JavaScript apps.", "wiki": "Apollo GraphQL", "url": "https://www.apollographql.com/docs/react/"},
    {"name": "Immer", "aliases": [], "tier": 4, "desc": "Immer is a library for working with immutable state using normal mutable JavaScript syntax.", "wiki": "Immer", "url": "https://immerjs.github.io/immer/"},
    {"name": "Immutable.js", "aliases": ["immutable"], "tier": 4, "desc": "Immutable.js provides persistent immutable collections for JavaScript.", "wiki": "Immutable.js", "url": "https://immutable-js.com"},
    {"name": "mathjs", "aliases": ["math.js"], "tier": 4, "desc": "mathjs is an extensive math library for JavaScript and Node.js.", "wiki": "Math.js", "url": "https://mathjs.org"},
    {"name": "Decimal.js", "aliases": ["decimal"], "tier": 5, "desc": "Decimal.js provides arbitrary-precision decimal arithmetic for JavaScript.", "url": "https://mikemcl.github.io/decimal.js/"},
    {"name": "uuid", "aliases": ["uuidjs"], "tier": 3, "desc": "uuid is a JavaScript library for generating RFC-compliant universally unique identifiers.", "url": "https://github.com/uuidjs/uuid"},
    {"name": "nanoid", "aliases": [], "tier": 4, "desc": "nanoid is a tiny, secure URL-friendly unique string ID generator for JavaScript.", "url": "https://github.com/ai/nanoid"},
    {"name": "Ajv", "aliases": ["ajv"], "tier": 4, "desc": "Ajv is a JSON Schema validator for JavaScript.", "wiki": "Ajv", "url": "https://ajv.js.org"},
    {"name": "Yup", "aliases": ["yup"], "tier": 4, "desc": "Yup is a JavaScript schema builder for value parsing and validation.", "url": "https://github.com/jquense/yup"},
    {"name": "markdown-it", "aliases": ["markdownit"], "tier": 4, "desc": "markdown-it is a fast, pluggable Markdown parser for JavaScript.", "url": "https://github.com/markdown-it/markdown-it"},
    {"name": "KaTeX", "aliases": ["katex"], "tier": 4, "desc": "KaTeX is a fast JavaScript library for rendering LaTeX math in the browser.", "wiki": "KaTeX", "url": "https://katex.org"},
    {"name": "MathJax", "aliases": ["mathjax"], "tier": 4, "desc": "MathJax is a JavaScript display engine for LaTeX, MathML, and AsciiMath.", "wiki": "MathJax", "url": "https://www.mathjax.org"},
    {"name": "ECharts", "aliases": ["echarts", "apache echarts"], "tier": 3, "desc": "Apache ECharts is a JavaScript charting and data-visualization library.", "wiki": "Apache ECharts", "url": "https://echarts.apache.org"},
    {"name": "Konva", "aliases": ["konvajs"], "tier": 4, "desc": "Konva is a 2D canvas library for desktop and mobile applications.", "url": "https://konvajs.org"},
    {"name": "Fabric.js", "aliases": ["fabricjs", "fabric"], "tier": 4, "desc": "Fabric.js is a powerful canvas library with an object model and SVG support.", "wiki": "Fabric.js", "url": "https://fabricjs.com"},
    {"name": "Paper.js", "aliases": ["paperjs"], "tier": 4, "desc": "Paper.js is an open-source vector graphics scripting framework for the canvas.", "wiki": "Paper.js", "url": "http://paperjs.org"},
    {"name": "Lottie", "aliases": ["lottie-web", "bodymovin"], "tier": 3, "desc": "Lottie is a library for rendering Bodymovin JSON animations in the browser.", "url": "https://airbnb.io/lottie"},
    {"name": "Swiper", "aliases": ["swiperjs"], "tier": 3, "desc": "Swiper is a modern touch slider and carousel library for JavaScript.", "url": "https://swiperjs.com"},
    {"name": "Flatpickr", "aliases": [], "tier": 3, "desc": "Flatpickr is a lightweight JavaScript date and time picker.", "url": "https://flatpickr.js.org"},
    {"name": "Luxon", "aliases": [], "tier": 4, "desc": "Luxon is a modern JavaScript library for dates and times.", "url": "https://moment.github.io/luxon"},
    {"name": "html2canvas", "aliases": ["html 2 canvas"], "tier": 3, "desc": "html2canvas renders DOM elements to canvas screenshots in the browser.", "url": "https://html2canvas.hertzen.com"},
    {"name": "JSZip", "aliases": ["jszip"], "tier": 3, "desc": "JSZip is a JavaScript library for creating, reading, and editing zip archives.", "url": "https://stuk.github.io/jszip"},
    {"name": "localForage", "aliases": ["localforage"], "tier": 4, "desc": "localForage is a fast, simple storage library with an async IndexedDB-backed API.", "url": "https://localforage.github.io/localForage"},
    {"name": "Dexie", "aliases": ["dexie.js"], "tier": 4, "desc": "Dexie is a wrapper library for IndexedDB with a concise query API.", "url": "https://dexie.org"},
    {"name": "PouchDB", "aliases": ["pouch db"], "tier": 4, "desc": "PouchDB is an open-source JavaScript database that syncs with CouchDB.", "wiki": "PouchDB", "url": "https://pouchdb.com"},
    {"name": "Hammer.js", "aliases": ["hammerjs", "hammer"], "tier": 3, "desc": "Hammer.js is a JavaScript library for multi-touch gestures.", "wiki": "Hammer.js", "url": "https://hammerjs.github.io"},
    {"name": "Interact.js", "aliases": ["interactjs"], "tier": 4, "desc": "Interact.js provides drag, drop, and resize interactions for web apps.", "url": "https://interactjs.io"},
    {"name": "AG Grid", "aliases": ["ag-grid"], "tier": 3, "desc": "AG Grid is a feature-rich JavaScript data grid for web applications.", "wiki": "AG Grid", "url": "https://www.ag-grid.com"},
    {"name": "Tabulator", "aliases": [], "tier": 4, "desc": "Tabulator is a JavaScript library for building interactive tables and data grids.", "url": "https://tabulator.info"},
    {"name": "SheetJS", "aliases": ["sheet js", "xlsx"], "tier": 3, "desc": "SheetJS is a JavaScript library for reading and writing spreadsheet files.", "url": "https://sheetjs.com"},
    {"name": "pdfmake", "aliases": ["pdf make"], "tier": 4, "desc": "pdfmake is a JavaScript library for generating PDF documents in the browser and Node.js.", "url": "https://pdfmake.github.io"},
    {"name": "FileSaver.js", "aliases": ["filesaver"], "tier": 4, "desc": "FileSaver.js implements client-side file saving in browsers.", "url": "https://github.com/eligrey/FileSaver.js"},
    {"name": "PeerJS", "aliases": ["peer js"], "tier": 4, "desc": "PeerJS is a JavaScript library that simplifies WebRTC peer-to-peer connections.", "url": "https://peerjs.com"},
    {"name": "Plyr", "aliases": [], "tier": 3, "desc": "Plyr is a simple, customizable HTML5 media player library.", "url": "https://plyr.io"},
    {"name": "GraphQL.js", "aliases": ["graphql-js", "graphql js"], "tier": 4, "desc": "GraphQL.js is the reference JavaScript implementation of GraphQL.", "url": "https://graphql.org/graphql-js"},
]


def main():
    data = json.loads((DATA / "questions.json").read_text())
    q = next(x for x in data["questions"] if x["id"] == "jslibrary")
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
        a["id"] = f"jslibrary-{i}"
    data["meta"]["answerCount"] = sum(len(x["answers"]) for x in data["questions"])
    (DATA / "questions.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"added {added} JS libraries; jslibrary now {len(q['answers'])} answers")
    print({t: sum(1 for a in q["answers"] if a["tier"] == t) for t in range(1, 7)})


if __name__ == "__main__":
    main()
