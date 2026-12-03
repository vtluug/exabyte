#!/usr/bin/env python3
"""Add the network device manufacturer prompt."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_questions import TIER_POINTS, norm, trim_desc  # noqa: E402

NETWORK = [
    {"name": "Cisco", "aliases": ["Cisco Systems"], "tier": 1, "desc": "Cisco Systems is a major American networking hardware and software company known for routers, switches, and collaboration products.", "url": "https://www.cisco.com"},
    {"name": "TP-Link", "aliases": ["TP Link", "tplink"], "tier": 1, "desc": "TP-Link is a Chinese networking equipment manufacturer known for routers, switches, and Wi-Fi gear.", "url": "https://www.tp-link.com"},
    {"name": "Netgear", "aliases": ["NETGEAR"], "tier": 1, "desc": "Netgear is an American networking company known for home routers, switches, and Wi-Fi products.", "url": "https://www.netgear.com"},
    {"name": "D-Link", "aliases": ["DLink", "D Link"], "tier": 1, "desc": "D-Link is a Taiwanese networking equipment manufacturer known for routers, switches, and cameras.", "url": "https://www.dlink.com"},
    {"name": "Linksys", "aliases": [], "tier": 1, "desc": "Linksys is a networking brand known for home routers and mesh Wi-Fi systems, now owned by Foxconn.", "url": "https://www.linksys.com"},
    {"name": "Ubiquiti", "aliases": ["Ubiquiti Networks"], "tier": 2, "desc": "Ubiquiti is an American networking company known for UniFi, EdgeMAX, and wireless broadband gear.", "url": "https://www.ui.com"},
    {"name": "Huawei", "aliases": ["Huawei Technologies"], "tier": 2, "desc": "Huawei is a Chinese networking and telecommunications equipment giant.", "url": "https://www.huawei.com"},
    {"name": "Juniper Networks", "aliases": ["Juniper"], "tier": 2, "desc": "Juniper Networks is an American networking company known for routers, switches, and security products.", "url": "https://www.juniper.net"},
    {"name": "Fortinet", "aliases": ["Fortinet Inc"], "tier": 2, "desc": "Fortinet is a cybersecurity and networking company known for FortiGate firewalls.", "url": "https://www.fortinet.com"},
    {"name": "Palo Alto Networks", "aliases": ["Palo Alto"], "tier": 2, "desc": "Palo Alto Networks is an American cybersecurity company known for next-generation firewalls.", "url": "https://www.paloaltonetworks.com"},
    {"name": "Check Point", "aliases": ["Check Point Software"], "tier": 2, "desc": "Check Point Software Technologies is an Israeli security company known for firewalls and VPN products.", "url": "https://www.checkpoint.com"},
    {"name": "Arista Networks", "aliases": ["Arista"], "tier": 3, "desc": "Arista Networks is an American company known for high-speed data center switches and network operating systems.", "url": "https://www.arista.com"},
    {"name": "Aruba Networks", "aliases": ["Aruba", "HPE Aruba"], "tier": 3, "desc": "Aruba Networks, now part of HPE, makes enterprise wireless access points and switches.", "url": "https://www.arubanetworks.com"},
    {"name": "MikroTik", "aliases": ["Mikrotik", "Mikro Tik"], "tier": 3, "desc": "MikroTik is a Latvian networking equipment manufacturer known for RouterOS and affordable routers.", "url": "https://mikrotik.com"},
    {"name": "H3C", "aliases": ["H3C Technologies"], "tier": 3, "desc": "H3C is a Chinese networking and enterprise IT company spun out of Huawei and 3Com.", "url": "https://www.h3c.com"},
    {"name": "Zyxel", "aliases": ["ZyXEL"], "tier": 3, "desc": "Zyxel is a Taiwanese networking equipment manufacturer for homes and businesses.", "url": "https://www.zyxel.com"},
    {"name": "Tenda", "aliases": ["Tenda Technology"], "tier": 3, "desc": "Tenda is a Chinese networking equipment manufacturer known for home routers and Wi-Fi products.", "url": "https://www.tenda.com.cn"},
    {"name": "Ruckus Networks", "aliases": ["Ruckus"], "tier": 3, "desc": "Ruckus Networks, part of CommScope, makes enterprise Wi-Fi access points and switches.", "url": "https://www.ruckusnetworks.com"},
    {"name": "Extreme Networks", "aliases": ["Extreme"], "tier": 3, "desc": "Extreme Networks is an American networking company known for enterprise switches and wireless gear.", "url": "https://www.extremenetworks.com"},
    {"name": "SonicWall", "aliases": ["SonicWALL"], "tier": 3, "desc": "SonicWall is an American cybersecurity company known for firewalls and network security appliances.", "url": "https://www.sonicwall.com"},
    {"name": "WatchGuard", "aliases": ["WatchGuard Technologies"], "tier": 3, "desc": "WatchGuard Technologies is an American network security company known for firewalls.", "url": "https://www.watchguard.com"},
    {"name": "Sophos", "aliases": ["Sophos Group"], "tier": 3, "desc": "Sophos is a British cybersecurity company known for firewalls and endpoint protection.", "url": "https://www.sophos.com"},
    {"name": "F5", "aliases": ["F5 Networks"], "tier": 3, "desc": "F5 is an American company known for application delivery controllers and network security.", "url": "https://www.f5.com"},
    {"name": "Citrix", "aliases": ["Citrix Systems"], "tier": 3, "desc": "Citrix is an American software company known for NetScaler application delivery controllers.", "url": "https://www.citrix.com"},
    {"name": "Barracuda Networks", "aliases": ["Barracuda"], "tier": 3, "desc": "Barracuda Networks is an American security and networking company known for email and web gateways.", "url": "https://www.barracuda.com"},
    {"name": "Cisco Meraki", "aliases": ["Meraki"], "tier": 3, "desc": "Cisco Meraki is a cloud-managed networking brand from Cisco.", "url": "https://meraki.cisco.com"},
    {"name": "ZTE", "aliases": ["Zhongxing Telecommunication Equipment"], "tier": 3, "desc": "ZTE is a Chinese telecommunications equipment and smartphone manufacturer.", "url": "https://www.zte.com.cn/global/"},
    {"name": "Nokia", "aliases": ["Nokia Networks"], "tier": 3, "desc": "Nokia is a Finnish telecommunications equipment company known for network infrastructure.", "url": "https://www.nokia.com"},
    {"name": "Ericsson", "aliases": ["Telefonaktiebolaget LM Ericsson"], "tier": 3, "desc": "Ericsson is a Swedish networking and telecommunications equipment company.", "url": "https://www.ericsson.com"},
    {"name": "Alcatel-Lucent", "aliases": ["Alcatel Lucent"], "tier": 3, "desc": "Alcatel-Lucent was a French-American telecommunications equipment company, now part of Nokia.", "url": "https://www.nokia.com"},
    {"name": "Adtran", "aliases": ["ADTRAN"], "tier": 3, "desc": "Adtran is an American networking and telecommunications equipment manufacturer.", "url": "https://www.adtran.com"},
    {"name": "A10 Networks", "aliases": ["A10"], "tier": 4, "desc": "A10 Networks is an American company known for application delivery controllers and DDoS protection.", "url": "https://www.a10networks.com"},
    {"name": "Radware", "aliases": ["Radware Ltd"], "tier": 4, "desc": "Radware is an Israeli company known for application delivery and DDoS protection.", "url": "https://www.radware.com"},
    {"name": "Forcepoint", "aliases": ["Forcepoint LLC"], "tier": 4, "desc": "Forcepoint is an American security company known for firewalls and data protection.", "url": "https://www.forcepoint.com"},
    {"name": "Ruijie Networks", "aliases": ["Ruijie"], "tier": 4, "desc": "Ruijie Networks is a Chinese networking company known for enterprise switches and wireless gear.", "url": "https://www.ruijienetworks.com"},
    {"name": "Fiberhome", "aliases": ["FiberHome"], "tier": 4, "desc": "Fiberhome is a Chinese telecommunications equipment manufacturer focused on optical networking.", "url": "https://www.fiberhome.com"},
    {"name": "Calix", "aliases": ["Calix Networks"], "tier": 4, "desc": "Calix is an American company providing broadband access equipment and cloud software.", "url": "https://www.calix.com"},
    {"name": "Ciena", "aliases": ["Ciena Corporation"], "tier": 4, "desc": "Ciena is an American networking company focused on optical transport and packet networking.", "url": "https://www.ciena.com"},
    {"name": "Infinera", "aliases": ["Infinera Corporation"], "tier": 4, "desc": "Infinera is an American optical networking equipment manufacturer.", "url": "https://www.infinera.com"},
    {"name": "Mellanox", "aliases": ["Mellanox Technologies"], "tier": 4, "desc": "Mellanox, now part of Nvidia, made high-performance network adapters and switches.", "url": "https://www.nvidia.com/en-us/networking/"},
    {"name": "Marvell", "aliases": ["Marvell Technology"], "tier": 3, "desc": "Marvell is a semiconductor company that makes networking, storage, and processor chips.", "url": "https://www.marvell.com"},
    {"name": "Broadcom", "aliases": ["Broadcom Inc"], "tier": 2, "desc": "Broadcom is a semiconductor company that supplies networking, broadband, and wireless chips.", "url": "https://www.broadcom.com"},
    {"name": "Qualcomm", "aliases": ["Qualcomm Technologies"], "tier": 2, "desc": "Qualcomm is a semiconductor company known for wireless and networking chips.", "url": "https://www.qualcomm.com"},
    {"name": "Realtek", "aliases": ["Realtek Semiconductor"], "tier": 2, "desc": "Realtek is a Taiwanese semiconductor company known for Ethernet and Wi-Fi chips.", "url": "https://www.realtek.com"},
    {"name": "MediaTek", "aliases": ["MediaTek Inc"], "tier": 2, "desc": "MediaTek is a Taiwanese semiconductor company known for Wi-Fi, broadband, and mobile chips.", "url": "https://www.mediatek.com"},
    {"name": "Cudy", "aliases": ["Cudy Technology"], "tier": 4, "desc": "Cudy is a Chinese networking brand known for affordable routers, switches, and Wi-Fi adapters.", "url": "https://www.cudy.com"},
    {"name": "Mercusys", "aliases": ["MERCUSYS"], "tier": 4, "desc": "Mercusys is a budget networking brand owned by TP-Link.", "url": "https://www.mercusys.com"},
    {"name": "Netis", "aliases": ["Netis Systems"], "tier": 5, "desc": "Netis is a Chinese networking equipment brand known for budget routers and adapters.", "url": "https://www.netis-systems.com"},
    {"name": "Totolink", "aliases": ["TOTOLINK"], "tier": 5, "desc": "Totolink is a Chinese networking equipment brand.", "url": "https://www.totolink.net"},
    {"name": "Edimax", "aliases": ["Edimax Technology"], "tier": 5, "desc": "Edimax is a Taiwanese networking equipment manufacturer.", "url": "https://www.edimax.com"},
    {"name": "TRENDnet", "aliases": ["Trendnet"], "tier": 4, "desc": "TRENDnet is an American networking equipment manufacturer.", "url": "https://www.trendnet.com"},
    {"name": "DrayTek", "aliases": ["Draytek"], "tier": 4, "desc": "DrayTek is a Taiwanese networking equipment manufacturer known for routers and VPN gear.", "url": "https://www.draytek.com"},
    {"name": "AVM", "aliases": ["AVM GmbH"], "tier": 4, "desc": "AVM is a German manufacturer known for Fritz!Box routers.", "url": "https://www.avm.de"},
    {"name": "Technicolor", "aliases": ["Technicolor SA"], "tier": 5, "desc": "Technicolor was a French company that made broadband gateways and set-top boxes.", "url": "https://www.technicolor.com"},
    {"name": "Sagemcom", "aliases": ["Sagemcom Broadband"], "tier": 5, "desc": "Sagemcom is a French manufacturer of broadband gateways and set-top boxes.", "url": "https://www.sagemcom.com"},
    {"name": "Peplink", "aliases": ["Peplink Holdings"], "tier": 4, "desc": "Peplink is a networking company known for multi-WAN routers and SD-WAN gear.", "url": "https://www.peplink.com"},
    {"name": "3Com", "aliases": ["3Com Corporation"], "tier": 4, "desc": "3Com was an early networking company known for Ethernet and network interface cards."},
    {"name": "Nortel", "aliases": ["Nortel Networks"], "tier": 4, "desc": "Nortel was a Canadian telecommunications and networking equipment company."},
    {"name": "Brocade", "aliases": ["Brocade Communications"], "tier": 4, "desc": "Brocade Communications was a networking company known for storage and data center switches, acquired by Broadcom."},
    {"name": "Foundry Networks", "aliases": ["Foundry"], "tier": 5, "desc": "Foundry Networks was a networking company known for high-performance switches, acquired by Brocade."},
    {"name": "Force10 Networks", "aliases": ["Force10"], "tier": 5, "desc": "Force10 Networks was a networking company known for data center switches, acquired by Dell."},
    {"name": "Enterasys", "aliases": ["Enterasys Networks"], "tier": 5, "desc": "Enterasys Networks was an enterprise networking company, later acquired by Extreme Networks."},
    {"name": "Cabletron", "aliases": ["Cabletron Systems"], "tier": 6, "desc": "Cabletron Systems was an early networking company that spun off Enterasys."},
    {"name": "Wellfleet", "aliases": ["Wellfleet Communications"], "tier": 6, "desc": "Wellfleet Communications was a router company that merged with SynOptics to form Bay Networks."},
    {"name": "SynOptics", "aliases": ["SynOptics Communications"], "tier": 6, "desc": "SynOptics was an early Ethernet networking company that merged with Wellfleet."},
    {"name": "Proteon", "aliases": ["Proteon Inc"], "tier": 6, "desc": "Proteon was an early networking company known for token ring and routers."},
]

INVALID = [
    {"match": ["router", "switch", "firewall", "access point", "modem", "gateway", "ethernet", "wifi", "wi-fi", "tcp/ip", "ip", "dns", "dhcp", "vpn", "poe", "lan", "wan", "vlan"], "message": "That is a device type or protocol, not a manufacturer."},
    {"match": ["openwrt", "pfsense", "opnsense", "dd-wrt", "tomato", "vyos", "routeros", "unifi", "amplifi", "edgeos", "junos", "ios", "nx-os", "eos", "pan-os", "fortios", "sophos xg", "cisco ios"], "message": "That is software or a product line, not a manufacturer."},
    {"match": ["google", "microsoft", "apple", "amazon", "meta", "netflix", "youtube", "cloudflare", "akamai", "aws", "azure", "comcast", "verizon", "at&t", "starlink", "spacex"], "message": "That is a service, platform, or ISP, not a network device manufacturer."},
    {"match": ["ieee", "ietf", "wi-fi alliance"], "message": "That is a standards organization, not a manufacturer."},
]


def main():
    data = json.loads((ROOT / "data" / "questions.json").read_text())
    if any(q["id"] == "netdevice" for q in data["questions"]):
        print("netdevice already exists")
        return
    keys = set()
    answers = []
    for e in NETWORK:
        name = e["name"].strip()
        key = norm(name)
        if key in keys:
            continue
        aliases = []
        for alias in e.get("aliases", []):
            k = norm(alias)
            if not k or k == key or k in keys:
                continue
            aliases.append(alias)
        tier = max(1, min(6, e.get("tier", 4)))
        answers.append({
            "name": name,
            "aliases": aliases,
            "tier": tier,
            "trap": False,
            "desc": trim_desc(e.get("desc", "")),
            "wiki": e.get("wiki"),
            "url": e.get("url"),
            "views": 0,
            "page_title": None,
            "source": "options expansion",
            "points": TIER_POINTS[tier],
            "manual_tier": True,
        })
        keys.add(key)
        keys.update(norm(x) for x in aliases)
    answers.sort(key=lambda a: (a["tier"], a["name"].lower()))
    for i, a in enumerate(answers, 1):
        a["id"] = f"netdevice-{i}"
    data["questions"].append({
        "id": "netdevice",
        "prompt": "Name a network device manufacturer",
        "short": "Network device manufacturer",
        "answers": answers,
        "invalid": INVALID,
    })
    data["meta"]["answerCount"] = sum(len(q["answers"]) for q in data["questions"])
    data["meta"]["promptCount"] = len(data["questions"])
    (ROOT / "data" / "questions.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print("netdevice", len(answers), "answers;", data["meta"]["promptCount"], "prompts;", data["meta"]["answerCount"], "total")


if __name__ == "__main__":
    main()
