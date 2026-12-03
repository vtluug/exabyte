#!/usr/bin/env python3
"""Add another large batch of JavaScript libraries."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, rebalance_tiers, trim_desc  # noqa: E402

LIBS = [
    {"name": "jQuery UI", "aliases": ["jqueryui"], "tier": 3, "desc": "jQuery UI is a curated set of user-interface interactions, effects, widgets, and themes for jQuery.", "wiki": "jQuery UI", "url": "https://jqueryui.com"},
    {"name": "jQuery Mobile", "aliases": ["jquerymobile"], "tier": 4, "desc": "jQuery Mobile is a touch-optimized web framework for building mobile web apps with jQuery.", "wiki": "jQuery Mobile", "url": "https://jquerymobile.com"},
    {"name": "Select2", "aliases": ["select 2"], "tier": 3, "desc": "Select2 is a jQuery-based replacement for select boxes with searching and remote data support.", "url": "https://select2.org"},
    {"name": "Choices.js", "aliases": ["choicesjs", "choices"], "tier": 4, "desc": "Choices.js is a lightweight, configurable select box and input library.", "url": "https://choices-js.github.io/Choices/"},
    {"name": "Tom Select", "aliases": ["tom-select"], "tier": 4, "desc": "Tom Select is a flexible, dependency-free select and autocomplete library.", "url": "https://tom-select.js.org"},
    {"name": "Tagify", "aliases": ["tagify"], "tier": 4, "desc": "Tagify is a lightweight tag-input library with autocomplete and drag-and-drop support.", "url": "https://yaireo.github.io/tagify/"},
    {"name": "Dropzone", "aliases": ["dropzonejs"], "tier": 3, "desc": "Dropzone is a JavaScript library for drag-and-drop file uploads with previews and progress.", "url": "https://www.dropzone.dev"},
    {"name": "Uppy", "aliases": [], "tier": 4, "desc": "Uppy is a modular file uploader for web browsers with support for remote sources and resumable uploads.", "url": "https://uppy.io"},
    {"name": "FilePond", "aliases": ["file pond"], "tier": 4, "desc": "FilePond is a flexible JavaScript file upload library with image previews and validation.", "url": "https://pqina.nl/filepond/"},
    {"name": "Cropper.js", "aliases": ["cropperjs"], "tier": 4, "desc": "Cropper.js is a JavaScript library for cropping and rotating images in the browser.", "url": "https://fengyuanchen.github.io/cropperjs/"},
    {"name": "PhotoSwipe", "aliases": ["photo swipe"], "tier": 4, "desc": "PhotoSwipe is a modular image gallery and lightbox library for touch and desktop.", "url": "https://photoswipe.com"},
    {"name": "Fancybox", "aliases": [], "tier": 4, "desc": "Fancybox is a library for displaying images, videos, and HTML content in a lightbox.", "url": "https://fancyapps.com/fancybox/"},
    {"name": "GLightbox", "aliases": ["glightbox"], "tier": 5, "desc": "GLightbox is a touch-friendly, dependency-free lightbox and gallery library.", "url": "https://biati-digital.github.io/glightbox/"},
    {"name": "Splide", "aliases": [], "tier": 3, "desc": "Splide is a lightweight, accessible slider and carousel library.", "url": "https://splidejs.com"},
    {"name": "Glide.js", "aliases": ["glidejs", "glide"], "tier": 4, "desc": "Glide.js is a dependency-free JavaScript slider and carousel.", "url": "https://glidejs.com"},
    {"name": "Slick Carousel", "aliases": ["slick", "slick-carousel"], "tier": 4, "desc": "Slick is a responsive carousel and slider library for jQuery and vanilla JavaScript.", "url": "https://kenwheeler.github.io/slick/"},
    {"name": "Embla Carousel", "aliases": ["embla"], "tier": 4, "desc": "Embla Carousel is a lightweight, extensible carousel library with touch support.", "url": "https://www.embla-carousel.com"},
    {"name": "AOS", "aliases": ["animate on scroll"], "tier": 4, "desc": "AOS is a library for animating elements as they scroll into view.", "url": "https://michalsnik.github.io/aos/"},
    {"name": "ScrollReveal", "aliases": ["scroll reveal"], "tier": 4, "desc": "ScrollReveal is a library for revealing elements with animations as the page scrolls.", "url": "https://scrollrevealjs.org"},
    {"name": "ScrollMagic", "aliases": [], "tier": 4, "desc": "ScrollMagic is a library for creating scroll-driven interactions and animations.", "url": "https://scrollmagic.io"},
    {"name": "Lenis", "aliases": [], "tier": 4, "desc": "Lenis is a lightweight library for smooth scrolling.", "url": "https://lenis.darkroom.engineering"},
    {"name": "Rellax", "aliases": [], "tier": 5, "desc": "Rellax is a small vanilla JavaScript parallax library.", "url": "https://dixonandmoe.com/rellax/"},
    {"name": "Vanilla-tilt.js", "aliases": ["vanilla tilt"], "tier": 4, "desc": "Vanilla-tilt.js is a smooth 3D tilt effect library for DOM elements.", "url": "https://micku7zu.github.io/vanilla-tilt.js/"},
    {"name": "tsParticles", "aliases": ["tsparticles"], "tier": 4, "desc": "tsParticles is a particle animation library for creating interactive backgrounds.", "url": "https://particles.js.org"},
    {"name": "Typed.js", "aliases": ["typedjs"], "tier": 4, "desc": "Typed.js is a library for typing animations on web pages.", "url": "https://mattboldt.com/demos/typed-js/"},
    {"name": "CountUp.js", "aliases": ["countup"], "tier": 4, "desc": "CountUp.js is a dependency-free animation library for numeric counters.", "url": "https://inorganik.github.io/countUp.js/"},
    {"name": "ApexCharts", "aliases": ["apex charts"], "tier": 3, "desc": "ApexCharts is a modern charting library with interactive SVG charts.", "url": "https://apexcharts.com"},
    {"name": "Frappe Charts", "aliases": ["frappe-charts"], "tier": 4, "desc": "Frappe Charts is a lightweight charting library for simple, responsive charts.", "url": "https://frappe.io/charts"},
    {"name": "uPlot", "aliases": ["u plot"], "tier": 5, "desc": "uPlot is a fast, tiny charting library for time-series data.", "url": "https://github.com/leeoniya/uPlot"},
    {"name": "OpenLayers", "aliases": ["open layers"], "tier": 3, "desc": "OpenLayers is a high-performance mapping library for interactive maps.", "wiki": "OpenLayers", "url": "https://openlayers.org"},
    {"name": "MapLibre GL JS", "aliases": ["maplibre"], "tier": 3, "desc": "MapLibre GL JS is an open-source library for vector maps in the browser.", "wiki": "MapLibre", "url": "https://maplibre.org"},
    {"name": "CesiumJS", "aliases": ["cesium"], "tier": 3, "desc": "CesiumJS is a JavaScript library for 3D geospatial visualization.", "wiki": "Cesium (software)", "url": "https://cesium.com/platform/cesiumjs/"},
    {"name": "deck.gl", "aliases": ["deckgl"], "tier": 4, "desc": "deck.gl is a WebGL-powered framework for large-scale data visualization.", "wiki": "Deck.gl", "url": "https://deck.gl"},
    {"name": "Showdown", "aliases": [], "tier": 4, "desc": "Showdown is a JavaScript Markdown to HTML converter.", "url": "https://showdownjs.com"},
    {"name": "unified", "aliases": [], "tier": 4, "desc": "unified is an ecosystem of plugins for parsing, transforming, and serializing content.", "url": "https://unifiedjs.com"},
    {"name": "sanitize-html", "aliases": ["sanitize html"], "tier": 4, "desc": "sanitize-html is a library for cleaning untrusted HTML.", "url": "https://github.com/apostrophecms/sanitize-html"},
    {"name": "Shiki", "aliases": [], "tier": 4, "desc": "Shiki is a syntax highlighter powered by TextMate grammars and themes.", "url": "https://shiki.style"},
    {"name": "Monaco Editor", "aliases": ["monaco"], "tier": 3, "desc": "Monaco Editor is the code editor that powers VS Code, available as a browser library.", "wiki": "Monaco (editor)", "url": "https://microsoft.github.io/monaco-editor/"},
    {"name": "Ace editor", "aliases": ["ace"], "tier": 4, "desc": "Ace is an embeddable code editor written in JavaScript.", "wiki": "Ace (editor)", "url": "https://ace.c9.io"},
    {"name": "TipTap", "aliases": ["tiptap"], "tier": 4, "desc": "TipTap is a headless rich-text editor framework built on ProseMirror.", "url": "https://tiptap.dev"},
    {"name": "ProseMirror", "aliases": ["prose mirror"], "tier": 4, "desc": "ProseMirror is a toolkit for building rich-text editors.", "url": "https://prosemirror.net"},
    {"name": "Slate", "aliases": ["slatejs"], "tier": 4, "desc": "Slate is a customizable framework for building rich-text editors in JavaScript.", "url": "https://www.slatejs.org"},
    {"name": "Lexical", "aliases": ["lexical editor"], "tier": 4, "desc": "Lexical is an extensible text editor framework from Meta.", "url": "https://lexical.dev"},
    {"name": "PDFLib", "aliases": ["pdf-lib"], "tier": 5, "desc": "PDFLib is a JavaScript library for creating and modifying PDF documents.", "url": "https://pdf-lib.js.org"},
    {"name": "html-to-image", "aliases": ["html to image"], "tier": 4, "desc": "html-to-image generates images from DOM nodes using SVG and canvas.", "url": "https://github.com/bubkoo/html-to-image"},
    {"name": "fflate", "aliases": [], "tier": 5, "desc": "fflate is a high-performance JavaScript library for compression and decompression.", "url": "https://101arrowz.github.io/fflate/"},
    {"name": "pako", "aliases": [], "tier": 4, "desc": "pako is a zlib port for JavaScript with fast compression and decompression.", "url": "https://nodeca.github.io/pako/"},
    {"name": "idb", "aliases": ["idb-keyval"], "tier": 4, "desc": "idb is a small promise-based wrapper for IndexedDB.", "url": "https://github.com/jakearchibald/idb"},
    {"name": "LokiJS", "aliases": ["lokijs", "loki js"], "tier": 5, "desc": "LokiJS is an in-memory JavaScript database with persistence and indexing.", "wiki": "LokiJS", "url": "https://techfort.github.io/LokiJS/"},
    {"name": "lowdb", "aliases": ["low db"], "tier": 4, "desc": "lowdb is a small local JSON database powered by Lodash.", "url": "https://github.com/typicode/lowdb"},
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
    print(f"added {added} libraries; jslibrary now {len(q['answers'])} answers")
    print({t: sum(1 for a in q["answers"] if a["tier"] == t) for t in range(1, 7)})


if __name__ == "__main__":
    main()
