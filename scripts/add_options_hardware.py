#!/usr/bin/env python3
"""Add mobile and consumer hardware makers, and broaden the hardware prompt."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from add_options_common import add_entries  # noqa: E402

HARDWARE = [
    {"name": "Xiaomi", "aliases": ["Mi"], "tier": 1, "desc": "Xiaomi is a Chinese electronics company known for smartphones, smart home devices, and lifestyle products.", "url": "https://www.mi.com"},
    {"name": "Oppo", "aliases": ["OPPO"], "tier": 2, "desc": "Oppo is a Chinese consumer electronics brand owned by BBK Electronics, known for smartphones and audio gear.", "url": "https://www.oppo.com"},
    {"name": "Vivo", "aliases": [], "tier": 2, "desc": "Vivo is a Chinese smartphone brand owned by BBK Electronics.", "url": "https://www.vivo.com"},
    {"name": "OnePlus", "aliases": ["One Plus"], "tier": 2, "desc": "OnePlus is a Chinese smartphone brand known for flagship-style phones at lower prices.", "url": "https://www.oneplus.com"},
    {"name": "Realme", "aliases": ["realme"], "tier": 3, "desc": "Realme is a Chinese smartphone brand spun out of Oppo.", "url": "https://www.realme.com"},
    {"name": "Nokia", "aliases": [], "tier": 1, "desc": "Nokia is a Finnish telecommunications and consumer electronics company known for mobile phones and network equipment.", "url": "https://www.nokia.com"},
    {"name": "BlackBerry", "aliases": ["RIM", "Research In Motion"], "tier": 2, "desc": "BlackBerry is a Canadian company known for keyboard smartphones and enterprise software.", "url": "https://www.blackberry.com"},
    {"name": "ZTE", "aliases": [], "tier": 3, "desc": "ZTE is a Chinese telecommunications equipment and smartphone manufacturer.", "url": "https://www.zte.com.cn/global/"},
    {"name": "Meizu", "aliases": [], "tier": 4, "desc": "Meizu is a Chinese consumer electronics company known for smartphones and audio players.", "url": "https://www.meizu.com"},
    {"name": "Honor", "aliases": ["HONOR"], "tier": 3, "desc": "Honor is a Chinese smartphone brand spun off from Huawei.", "url": "https://www.honor.com"},
    {"name": "Nothing", "aliases": ["Nothing Technology"], "tier": 4, "desc": "Nothing is a London-based consumer technology company known for transparent-design smartphones and audio products.", "url": "https://nothing.tech"},
    {"name": "Fairphone", "aliases": ["Fair Phone"], "tier": 5, "desc": "Fairphone is a Dutch company making smartphones with ethically sourced and repairable designs.", "url": "https://www.fairphone.com"},
    {"name": "TCL", "aliases": [], "tier": 4, "desc": "TCL is a Chinese electronics company known for televisions, smartphones, and display panels.", "url": "https://www.tcl.com"},
    {"name": "Infinix", "aliases": [], "tier": 4, "desc": "Infinix is a Hong Kong-based smartphone brand owned by Transsion, popular in emerging markets."},
    {"name": "Tecno", "aliases": ["TECNO"], "tier": 4, "desc": "Tecno is a smartphone brand owned by Transsion, focused on African and emerging markets."},
    {"name": "itel", "aliases": [], "tier": 5, "desc": "itel is a budget phone brand owned by Transsion."},
    {"name": "Micromax", "aliases": ["Micromax Informatics"], "tier": 4, "desc": "Micromax is an Indian consumer electronics company known for budget smartphones."},
    {"name": "Lava", "aliases": ["Lava International"], "tier": 5, "desc": "Lava is an Indian mobile phone manufacturer."},
    {"name": "Karbonn", "aliases": ["Karbonn Mobiles"], "tier": 5, "desc": "Karbonn is an Indian mobile phone brand."},
    {"name": "Wiko", "aliases": [], "tier": 5, "desc": "Wiko is a French smartphone brand."},
    {"name": "Umidigi", "aliases": ["UMIDIGI"], "tier": 6, "desc": "Umidigi is a Chinese smartphone brand."},
    {"name": "Doogee", "aliases": ["DOOGEE"], "tier": 6, "desc": "Doogee is a Chinese rugged smartphone brand."},
    {"name": "Oukitel", "aliases": ["OUKITEL"], "tier": 6, "desc": "Oukitel is a Chinese smartphone and rugged device brand."},
    {"name": "Blackview", "aliases": ["Blackview phones"], "tier": 6, "desc": "Blackview is a Chinese smartphone and rugged device brand."},
    {"name": "Cubot", "aliases": ["CUBOT"], "tier": 6, "desc": "Cubot is a Chinese smartphone brand."},
    {"name": "Unihertz", "aliases": ["Unihertz phones"], "tier": 6, "desc": "Unihertz is a Chinese company making small and rugged smartphones."},
    {"name": "Sony Ericsson", "aliases": ["Sony-Ericsson"], "tier": 3, "desc": "Sony Ericsson was a joint venture between Sony and Ericsson that made mobile phones."},
    {"name": "Ericsson", "aliases": [], "tier": 4, "desc": "Ericsson is a Swedish networking and telecommunications company that once made mobile phones."},
    {"name": "Siemens", "aliases": ["Siemens Mobile"], "tier": 4, "desc": "Siemens is a German industrial and electronics company that once made mobile phones."},
    {"name": "Palm", "aliases": ["Palm Inc."], "tier": 4, "desc": "Palm was an American company known for early smartphones and PDAs."},
    {"name": "Handspring", "aliases": [], "tier": 5, "desc": "Handspring was a PDA and smartphone company founded by Palm veterans."},
    {"name": "Compaq", "aliases": ["Compaq Computer"], "tier": 2, "desc": "Compaq was an American computer manufacturer known for PCs and servers, later acquired by HP."},
    {"name": "eMachines", "aliases": ["e machines"], "tier": 4, "desc": "eMachines was a budget PC manufacturer later acquired by Gateway."},
    {"name": "Packard Bell", "aliases": ["PackardBell"], "tier": 4, "desc": "Packard Bell is a European PC manufacturer."},
    {"name": "Kyocera", "aliases": [], "tier": 5, "desc": "Kyocera is a Japanese electronics company known for printers, ceramics, and rugged phones."},
    {"name": "Casio", "aliases": [], "tier": 5, "desc": "Casio is a Japanese electronics company known for calculators, watches, and rugged devices."},
    {"name": "Mitsubishi", "aliases": ["Mitsubishi Electric"], "tier": 5, "desc": "Mitsubishi is a Japanese conglomerate with electronics and computer products."},
    {"name": "Sanyo", "aliases": [], "tier": 5, "desc": "Sanyo was a Japanese electronics company known for batteries and consumer devices."},
    {"name": "Jolla", "aliases": ["Jolla Mobile"], "tier": 5, "desc": "Jolla is a Finnish company behind Sailfish OS and its smartphones."},
    {"name": "Gionee", "aliases": [], "tier": 5, "desc": "Gionee is a Chinese smartphone brand."},
    {"name": "LeEco", "aliases": ["Le Eco"], "tier": 5, "desc": "LeEco was a Chinese conglomerate that made smartphones and streaming devices."},
    {"name": "Smartisan", "aliases": [], "tier": 6, "desc": "Smartisan was a Chinese smartphone brand known for its custom Android interface."},
    {"name": "Ulefone", "aliases": ["ULEFONE"], "tier": 6, "desc": "Ulefone is a Chinese rugged smartphone brand."},
    {"name": "Vertu", "aliases": [], "tier": 6, "desc": "Vertu was a luxury mobile phone brand spun out of Nokia."},
    {"name": "CAT", "aliases": ["CAT phones", "Caterpillar phones"], "tier": 5, "desc": "CAT phones are rugged smartphones branded by Caterpillar and made under license."},
    {"name": "Energizer", "aliases": ["Energizer phones"], "tier": 6, "desc": "Energizer-branded phones are rugged handsets made under license."},
]


def main():
    add_entries("hardware", HARDWARE)
    path = ROOT / "data" / "questions.json"
    data = json.loads(path.read_text())
    q = next(x for x in data["questions"] if x["id"] == "hardware")
    q["prompt"] = "Name a device manufacturer"
    for rule in q.get("invalid", []):
        rule["message"] = "That is not a device manufacturer."
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(q["prompt"], len(q["answers"]))


if __name__ == "__main__":
    main()
