#!/usr/bin/env python3
"""Add Android ROMs from musabcel/android_rom_list."""
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from add_options_common import add_entries  # noqa: E402

URL = "https://raw.githubusercontent.com/musabcel/android_rom_list/refs/heads/master/README.md"
UA = "ExabyteGame/1.0 (local educational project)"

TIER3 = {
    "Lineage OS", "GrapheneOS", "CalyxOS", "Pixel Experience", "CrDroid",
    "Resurrection Remix OS", "Paranoid Android", "AOKP", "Omni ROM",
    "SlimRoms", "Evolution X", "Havoc OS", "Dirty Unicorns", "MIUI EU",
    "MIUI Global",
}
TIER4 = {
    "Arrow OS", "Bliss ROMs", "Carbon ROM", "AOSiP", "AOSP Extended",
    "Dot OS", "PixelOS", "Project Elixir", "Project Sakura", "Syberia OS",
    "Viper OS", "Nitrogen OS", "Bootleggers ROM", "CandyRoms", "Cherish OS",
    "CipherOS", "Colt OS", "Corvus ROM", "Derpfest", "DivestOS", "eFoundation",
    "Evervolv", "Fluid OS", "Halogen OS", "iodéOS", "Komodo OS", "Legion OS",
    "LMODroid", "MoKee ROM", "Nusantara Project", "Octavi OS", "Pixys OS",
    "POSP", "Proton AOSP", "ReloadedOS", "SparkOS", "Stag OS", "StatiXOS",
    "Superior OS", "Tequila OS", "Tipsy OS", "Validus OS", "Voltage OS",
    "WaveOS", "Xenon HD", "YAAP AOSP", "ZeusOS",
}
TIER6 = {
    "2by2 Project", "AmogOS Rom", "AmyROM", "BsdkOS", "ClownUI", "HentaiOS",
    "LessAOSP", "Mallu OS", "Miku UI", "SerasaOS", "SoniUI", "Weeb Projekt",
    "Advanced XPerience OS", "AlrightOS", "CAF Extended", "Fork LineageOS",
}
SKIP = {"AuroraDroid"}


def get_text():
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read().decode("utf-8")


def parse_section(text, miui=False):
    entries = []
    for line in text.splitlines():
        match = re.match(r"^- \*\*(.+?)\*\*\s*\|\s*(.+)$", line.strip())
        if not match:
            continue
        name = match.group(1).strip()
        if name in SKIP:
            continue
        links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", match.group(2))
        if not links:
            continue
        preferred = None
        for label, link in links:
            if label.lower() in {"web", "gitlab", "github", "telegram"}:
                preferred = link
                if label.lower() == "web":
                    break
        url = preferred or links[0][1]
        if name == "UlimateOS":
            name = "UltimateOS"
            aliases = ["UlimateOS"]
        else:
            aliases = []
        for suffix in (" ROM", " OS", " Project"):
            if name.endswith(suffix):
                short = name[: -len(suffix)].strip()
                if short and short not in aliases:
                    aliases.append(short)
                break
        if name.startswith("MIUI ") and name not in {"MIUI EU", "MIUI Global"}:
            short = name[5:].strip()
            if short and short not in aliases:
                aliases.append(short)
        tier = 3 if name in TIER3 else 4 if name in TIER4 else 6 if name in TIER6 else 5
        if miui:
            if name in {"MIUI EU", "MIUI Global"}:
                desc = f"{name} is an official MIUI release channel."
            else:
                desc = f"{name} is a custom MIUI-based Android ROM."
        else:
            desc = f"{name} is a custom Android ROM."
        entries.append({
            "name": name,
            "aliases": aliases,
            "tier": tier,
            "desc": desc,
            "url": url,
            "wiki": None,
        })
    return entries


def main():
    text = get_text()
    parts = re.split(r"<h1[^>]*>", text)
    main_roms = parse_section(parts[1], miui=False) if len(parts) > 1 else []
    miui_roms = parse_section(parts[2], miui=True) if len(parts) > 2 else []
    print(f"parsed {len(main_roms)} Android ROMs and {len(miui_roms)} MIUI ROMs")
    add_entries("mobiledistro", main_roms + miui_roms, source="android rom list")


if __name__ == "__main__":
    main()
