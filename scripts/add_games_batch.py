#!/usr/bin/env python3
"""Add a batch of open-source games and the Tux Kart alias."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, rebalance_tiers, trim_desc  # noqa: E402

GAMES = [
    {"name": "Flare", "aliases": ["flare rpg"], "tier": 5, "desc": "Flare is an open-source action RPG engine with a full campaign and modding tools.", "wiki": "Flare (video game)", "url": "https://flarerpg.org"},
    {"name": "FreedroidRPG", "aliases": ["freedroid"], "tier": 5, "desc": "FreedroidRPG is an open-source isometric action RPG set in a post-apocalyptic world.", "wiki": "FreedroidRPG", "url": "https://www.freedroid.org"},
    {"name": "Summoning Wars", "aliases": [], "tier": 6, "desc": "Summoning Wars is an open-source action RPG with a hack-and-slash combat system.", "wiki": "Summoning Wars"},
    {"name": "OpenDungeons", "aliases": [], "tier": 6, "desc": "OpenDungeons is an open-source real-time strategy game about building and defending dungeons.", "wiki": "OpenDungeons", "url": "https://opendungeons.github.io"},
    {"name": "Spring: 1944", "aliases": ["spring 1944"], "tier": 6, "desc": "Spring: 1944 is an open-source World War II real-time strategy game built on the Spring engine.", "wiki": "Spring: 1944", "url": "https://spring1944.net"},
    {"name": "FreeCol", "aliases": [], "tier": 4, "desc": "FreeCol is an open-source colonization strategy game inspired by Sid Meier's Colonization.", "wiki": "FreeCol", "url": "https://www.freecol.org"},
    {"name": "OpenLieroX", "aliases": ["open liero x"], "tier": 5, "desc": "OpenLieroX is an open-source 2D shooter inspired by Liero, with network play and mods.", "wiki": "OpenLieroX", "url": "https://www.openlierox.net"},
    {"name": "Pingus", "aliases": [], "tier": 5, "desc": "Pingus is an open-source puzzle game inspired by Lemmings, starring penguins.", "wiki": "Pingus", "url": "https://pingus.seul.org"},
    {"name": "Extreme Tux Racer", "aliases": ["tux racer", "extremetuxracer"], "tier": 5, "desc": "Extreme Tux Racer is an open-source downhill racing game starring Tux.", "wiki": "Tux Racer", "url": "https://extremetuxracer.com"},
    {"name": "Unknown Horizons", "aliases": [], "tier": 5, "desc": "Unknown Horizons is an open-source economic strategy and city-building game.", "wiki": "Unknown Horizons", "url": "https://unknown-horizons.org"},
    {"name": "Speed Dreams", "aliases": [], "tier": 5, "desc": "Speed Dreams is an open-source racing simulator forked from TORCS.", "wiki": "Speed Dreams", "url": "https://www.speed-dreams.net"},
    {"name": "The Powder Toy", "aliases": ["powder toy"], "tier": 4, "desc": "The Powder Toy is an open-source falling-sand physics sandbox.", "wiki": "The Powder Toy", "url": "https://powdertoy.co.uk"},
    {"name": "OpenHV", "aliases": ["open hv"], "tier": 6, "desc": "OpenHV is an open-source real-time strategy game based on OpenRA.", "wiki": "OpenHV", "url": "https://www.openhv.net"},
    {"name": "Wyrmsun", "aliases": [], "tier": 6, "desc": "Wyrmsun is an open-source real-time strategy game with a fantasy setting.", "wiki": "Wyrmsun", "url": "https://andrettin.github.io"},
    {"name": "Voxelands", "aliases": [], "tier": 6, "desc": "Voxelands is an open-source voxel sandbox game derived from Minetest.", "wiki": "Voxelands"},
    {"name": "Freeminer", "aliases": [], "tier": 6, "desc": "Freeminer is an open-source voxel sandbox game based on Minetest.", "wiki": "Freeminer"},
    {"name": "Terasology", "aliases": [], "tier": 4, "desc": "Terasology is an open-source voxel world game with a modular Java engine.", "wiki": "Terasology", "url": "https://terasology.org"},
    {"name": "OpenSonic", "aliases": ["open sonic"], "tier": 6, "desc": "OpenSonic is an open-source Sonic the Hedgehog-inspired platformer engine.", "wiki": "OpenSonic", "url": "https://opensnc.sourceforge.net"},
    {"name": "Daimonin", "aliases": [], "tier": 6, "desc": "Daimonin is an open-source isometric MMORPG with a tile-based world.", "wiki": "Daimonin", "url": "https://www.daimonin.org"},
    {"name": "OpenClonk", "aliases": [], "tier": 5, "desc": "OpenClonk is an open-source action strategy game about mining, settling, and fighting.", "wiki": "OpenClonk", "url": "https://www.openclonk.org"},
    {"name": "OpenCity", "aliases": [], "tier": 6, "desc": "OpenCity is an open-source 3D city-building game.", "wiki": "OpenCity", "url": "https://opencity.sourceforge.net"},
    {"name": "Abuse", "aliases": [], "tier": 6, "desc": "Abuse is a classic run-and-gun platformer whose source code was released as open source.", "wiki": "Abuse (video game)"},
    {"name": "Kobo Deluxe", "aliases": ["kobo deluxe"], "tier": 6, "desc": "Kobo Deluxe is an open-source scrolling shooter based on the classic Kobo game.", "wiki": "Kobo Deluxe"},
    {"name": "Daimonin", "aliases": [], "tier": 6, "desc": "Daimonin is an open-source isometric MMORPG with a tile-based world.", "wiki": "Daimonin", "url": "https://www.daimonin.org"},
]


def main():
    data = json.loads((DATA / "questions.json").read_text())
    q = next(x for x in data["questions"] if x["id"] == "game")
    for a in q["answers"]:
        if a["name"] == "SuperTuxKart":
            for alias in ("Tux Kart", "TuxKart", "Super Tux Kart"):
                if alias.lower() not in {x.lower() for x in a["aliases"]}:
                    a["aliases"].append(alias)

    existing = {norm(a["name"]) for a in q["answers"]}
    for a in q["answers"]:
        existing.update(norm(x) for x in a.get("aliases", []))
    added = 0
    for entry in GAMES:
        key = norm(entry["name"])
        if key in existing:
            continue
        tier = max(1, min(6, entry["tier"]))
        q["answers"].append({
            "id": "temp",
            "name": entry["name"],
            "aliases": entry.get("aliases", []),
            "source": "manual",
            "views": 0,
            "page_title": None,
            "desc": trim_desc(entry["desc"]),
            "wiki": entry.get("wiki"),
            "url": entry.get("url"),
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
        a["id"] = f"game-{i}"
    data["meta"]["answerCount"] = sum(len(x["answers"]) for x in data["questions"])
    (DATA / "questions.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"added {added} games; game category now {len(q['answers'])} answers")
    print({t: sum(1 for a in q["answers"] if a["tier"] == t) for t in range(1, 7)})


if __name__ == "__main__":
    main()
