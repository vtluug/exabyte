#!/usr/bin/env python3
"""Extract candidate answers from cached Wikipedia list pages."""
import json
import re
import html
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "data" / "wiki"

GENERIC = {
    "List of web browsers", "List of programming languages", "List of Linux distributions",
    "List of operating systems", "List of computer hardware manufacturers",
    "Comparison of operating system kernels", "Web browser", "Browser engine",
    "Programming language", "Linux distribution", "Operating system", "Kernel (operating system)",
    "Computer hardware", "Computer case", "Motherboard", "Central processing unit",
    "Graphics processing unit", "Hard disk drive", "Solid-state drive", "Power supply unit",
    "Random-access memory", "Computer cooling", "Computer fan", "Computer keyboard",
    "Computer mouse", "Webcam", "Modem", "Network interface controller", "Sound card",
    "TV tuner card", "USB flash drive", "Image scanner", "Headphones", "Loudspeaker",
    "Joystick", "Video card", "Computer monitor", "Smartglasses", "Virtual reality headset",
    "Linux", "GNU", "Unix", "Android (operating system)", "Free software", "Package manager",
    "Desktop environment", "Window manager", "X Window System", "Wayland (protocol)",
    "Systemd", "Unix shell", "Shell (computing)", "Scripting language", "Markup language",
    "Query language", "Assembly language", "Esoteric programming language",
    "ISO/IEC 8652", "ISO/IEC 9899", "ISO/IEC 14882", "ISO/IEC 23270",
}


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def clean(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S | re.I)
    text = re.sub(r"<ref[^>]*/>", "", text, flags=re.I)
    text = re.sub(r"\{\{[^{}]*\}\}", "", text)
    text = text.replace("'''", "").replace("''", "")
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("\u2013", "-").replace("\u2014", "-").replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip(" ,;:")
    return text


def link_pairs(line: str):
    """Return (target, display) for each wiki link on a line."""
    out = []
    for m in re.finditer(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]", line):
        target = clean(m.group(1))
        display = clean(m.group(2) or m.group(1))
        if target and not re.match(r"(File|Image|Category|Template|Portal|Help|Wikipedia):", target, re.I):
            out.append((target, display))
    return out


def pretty_name(display: str, target: str) -> str:
    name = display
    # Drop trailing descriptive parentheticals, but keep meaningful ones.
    while True:
        m = re.search(r"\s*\(([^()]*)\)\s*$", name)
        if not m:
            break
        inner = m.group(1).lower()
        keep = ("windows" in inner and "windows" in name.lower()) or inner in {"a", "an", "the"}
        if keep:
            break
        name = name[: m.start()].strip()
    name = re.split(r"\s+-\s+", name)[0]
    name = re.sub(r"\s+", " ", name).strip(" ,;:")
    # If the display was basically a sentence, fall back to the article title.
    if len(name) > 60 or name.lower().startswith(("this ", "a ", "an ", "the ")):
        name = re.sub(r"\s*\([^()]*\)\s*$", "", target).strip()
    return name


class Dataset:
    def __init__(self):
        self.items = {k: [] for k in ["browser", "language", "distro", "kernel", "os", "hardware", "hosting"]}
        self._seen = {k: {} for k in self.items}
        self._seen_target = {k: {} for k in self.items}

    def add(self, cat, name, target=None, aliases=None, source=None):
        name = clean(name)
        if not name:
            return
        norm = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
        norm = (norm.replace("c++", "cpp").replace("c#", "csharp").replace("f#", "fsharp")
                .replace("j#", "jsharp").replace("j++", "jpp").replace("c--", "cminusminus")
                .replace("c*", "cstar").replace("a+", "aplus"))
        norm = re.sub(r"[^a-z0-9]+", "", norm)
        allowed_generic = {"linux"} if cat == "kernel" else set()
        if not norm or (norm in {re.sub(r"[^a-z0-9]", "", x.lower()) for x in GENERIC} and norm not in allowed_generic):
            return
        existing = self._seen[cat].get(norm)
        if existing is None and target:
            existing = self._seen_target[cat].get(target)
        if existing is not None:
            item = existing
            if name.lower() != item["name"].lower() and name not in item["aliases"]:
                item["aliases"].append(name)
            for a in aliases or []:
                a = clean(a)
                if a and a.lower() != item["name"].lower() and a not in item["aliases"]:
                    item["aliases"].append(a)
            if target and not item.get("wiki"):
                item["wiki"] = target
            return
        item = {
            "id": f"{cat}-{len(self.items[cat]) + 1}",
            "name": name,
            "wiki": target or None,
            "aliases": [],
            "source": source or "",
        }
        for a in aliases or []:
            a = clean(a)
            if a and a.lower() != name.lower() and a not in item["aliases"]:
                item["aliases"].append(a)
        self.items[cat].append(item)
        self._seen[cat][norm] = item
        if target:
            self._seen_target[cat][target] = item


def lines_between(text, start_pat, end_pat):
    started = False
    out = []
    for line in text.splitlines():
        if not started:
            if re.search(start_pat, line):
                started = True
            continue
        if re.search(end_pat, line):
            break
        out.append(line)
    return out


def parse_browsers(ds):
    text = strip_comments((WIKI / "List_of_web_browsers.wiki").read_text())
    body = lines_between(text, r"^==\s*Graphical\s*==", r"^==\s*See also\s*==")
    block = {
        "Web browser", "Browser engine", "Comparison of browser engines", "HTML", "CSS",
        "JavaScript", "World Wide Web", "Internet", "Microsoft Windows", "MacOS", "Linux",
        "Android (operating system)", "IOS", "AmigaOS", "Maemo", "MeeGo", "Firefox OS",
        "ChromeOS", "SteamOS", "Microsoft", "Google", "Apple Inc.", "Mozilla", "Mozilla Foundation",
        "Opera Software", "Samsung Electronics", "Amazon (company)", "Yahoo!", "AOL", "Netscape",
        "KDE", "GNOME", "Qt (software)", "WebKit", "Blink (browser engine)", "Gecko (software)",
        "Servo (software)", "Presto (browser engine)", "Trident (software)", "EdgeHTML",
        "Goanna", "KHTML", "Tasman (browser engine)", "Unix", "FreeBSD", "NetBSD", "OpenBSD",
        "Solaris (operating system)", "Haiku (operating system)", "BeOS", "OS/2", "RISC OS",
    }
    for line in body:
        if not re.match(r"^\*+", line):
            continue
        links = link_pairs(line)
        if not links:
            continue
        target, display = links[0]
        if target in block or any(x in target.lower() for x in ("browser engine", "layout engine")):
            continue
        name = pretty_name(display, target)
        ds.add("browser", name, target, [display] if display != name else [], "List of web browsers")

    # A few canonical names / must-have aliases.
    aliases = {
        "Firefox": ["Mozilla Firefox"],
        "Google Chrome": ["Chrome"],
        "Microsoft Edge": ["Edge"],
        "Internet Explorer": ["IE"],
        "Opera (web browser)": ["Opera"],
        "Safari (web browser)": ["Safari"],
        "Brave (web browser)": ["Brave"],
        "Vivaldi (web browser)": ["Vivaldi"],
        "Tor Browser": ["Tor"],
        "Chromium (web browser)": ["Chromium"],
        "GNOME Web": ["Epiphany"],
        "GNU IceCat": ["IceCat"],
        "LibreWolf": ["Libre Wolf"],
        "Konqueror": ["KHTML browser"],
    }
    for item in ds.items["browser"]:
        for key, al in aliases.items():
            if item["name"] == key or item.get("wiki") == key:
                item["aliases"].extend(a for a in al if a.lower() != item["name"].lower())


def parse_languages(ds):
    text = strip_comments((WIKI / "List_of_programming_languages.wiki").read_text())
    body = lines_between(text, r"^==\s*A\s*==", r"^==\s*See also\s*==")
    block = {
        "Programming language", "Esoteric programming language", "List of programming languages",
        "Comparison of programming languages", "Timeline of programming languages",
        "History of programming languages", "Markup language", "Query language",
        "Scripting language", "Unix shell", "Shell (computing)",
    }
    for line in body:
        if not re.match(r"^\*+", line):
            continue
        links = link_pairs(line)
        if not links:
            continue
        target, display = links[0]
        if target in block or target.startswith(("ISO", "ANSI", "IEEE")):
            continue
        name = pretty_name(display, target)
        ds.add("language", name, target, [display] if display != name else [], "List of programming languages")

    curated = [
        ("Assembly", "Assembly language", ["ASM", "assembly language"]),
        ("Visual Basic", "Visual Basic (.NET)", ["VB", "VB.NET", "Visual Basic .NET"]),
        ("Visual Basic (classic)", "Visual Basic (classic)", ["VB6", "Visual Basic 6"]),
    ]
    for name, wiki, aliases in curated:
        ds.add("language", name, wiki, aliases, "curated language list")


def parse_distros(ds):
    text = strip_comments((WIKI / "List_of_Linux_distributions.wiki").read_text())
    body = lines_between(text, r"^==\s*Debian-based\s*==", r"^==\s*See also\s*==")
    block = {
        "Linux", "Linux distribution", "Linux kernel", "GNU", "Free software", "Package manager",
        "Desktop environment", "Window manager", "X Window System", "Wayland (protocol)",
        "Systemd", "Init", "Android (operating system)",
        "Software release life cycle", "Rolling release", "Live CD", "Free and open-source software",
    }
    for line in body:
        # Table rows: only the first (name) cell, not the description cell.
        if re.match(r"^\|\s*\[\[[^\]]+\]\](?:\s*\([^)]*\))?\s*$", line):
            links = link_pairs(line)
            target, display = links[0]
            if target in block:
                continue
            name = pretty_name(display, target)
            ds.add("distro", name, target, [display] if display != name else [], "List of Linux distributions")
        elif re.match(r"^\*+\s*\[\[", line) or re.match(r"^\[\[", line):
            links = link_pairs(line)
            if not links:
                continue
            target, display = links[0]
            if target in block:
                continue
            name = pretty_name(display, target)
            ds.add("distro", name, target, [display] if display != name else [], "List of Linux distributions")


def parse_kernels(ds):
    text = strip_comments((WIKI / "Comparison_of_operating_system_kernels.wiki").read_text())
    body = lines_between(text, r"^==\s*Feature overview\s*==", r"^==\s*Failure analysis")
    plain = {"VMkernel", "Windows 9x kernel", "Zircon"}
    # Skip the table header (it also uses "!" cells); data starts after the
    # first row separator following the RTC header line.
    start = 0
    for i, line in enumerate(body):
        if line.startswith("!") and "Can keep" in line:
            for j in range(i + 1, len(body)):
                if body[j].startswith("|-"):
                    start = j + 1
                    break
            break
    for line in body[start:]:
        if not line.startswith("!") or "Kernel name" in line:
            continue
        links = link_pairs(line)
        raw = clean(re.sub(r"^!\s*", "", line))
        if not links and raw not in plain:
            continue
        if links:
            target, display = links[0]
            name = pretty_name(display, target)
        else:
            target = None
            name = raw
        name = re.sub(r"\s+kernel$", "", name, flags=re.I)
        if name.lower() in {"kernel name", "kernel log"}:
            continue
        ds.add("kernel", name, target, [display] if links and display != name else [], "Comparison of operating system kernels")

    curated = {
        "Linux": (["Linux kernel"], "Linux kernel"),
        "Windows NT": (["NT kernel", "Windows NT kernel", "NT"], "Architecture of Windows NT"),
        "XNU": (["Darwin kernel"], "XNU"),
        "Zircon": (["Fuchsia kernel"], "Zircon (kernel)"),
        "GNU Hurd": (["Hurd"], "GNU Hurd"),
        "GNU Mach": (["GNU Mach microkernel"], "GNU Mach"),
        "seL4": (["sel4"], "SeL4"),
        "MINIX 3": (["MINIX"], "MINIX 3"),
        "QNX": (["QNX Neutrino", "Neutrino"], "QNX"),
        "VxWorks": ([], "VxWorks"),
        "RTEMS": ([], "RTEMS"),
        "FreeRTOS": ([], "FreeRTOS"),
        "Zephyr": (["Zephyr RTOS"], "Zephyr (operating system)"),
        "NuttX": ([], "NuttX"),
        "Contiki": ([], "Contiki"),
        "RIOT": (["RIOT OS"], "RIOT (operating system)"),
        "Tock": ([], "Tock (operating system)"),
        "Hubris": ([], "Hubris (operating system)"),
        "Redox": (["Redox OS"], "Redox (operating system)"),
        "SerenityOS": (["Serenity OS"], "SerenityOS"),
        "HelenOS": ([], "HelenOS"),
        "Haiku kernel": (["Haiku"], "Haiku (operating system)"),
        "Asterinas": ([], "Asterinas"),
        "Theseus": ([], "Theseus (operating system)"),
        "Unikraft": ([], "Unikraft"),
        "OSv": ([], "OSv"),
        "IncludeOS": ([], "IncludeOS"),
        "MirageOS": ([], "MirageOS"),
        "Rump kernel": ([], "Rump kernel"),
        "DragonFly BSD": (["DragonFly kernel"], "DragonFly BSD"),
        "illumos": ([], "Illumos"),
        "Plan 9": ([], "Plan 9 from Bell Labs"),
        "Inferno": ([], "Inferno (operating system)"),
        "Solaris": ([], "Solaris (operating system)"),
        "FreeBSD": ([], "FreeBSD"),
        "NetBSD": ([], "NetBSD"),
        "OpenBSD": ([], "OpenBSD"),
        "NetWare": ([], "NetWare"),
        "OS/2": ([], "OS/2"),
        "ReactOS": ([], "ReactOS"),
        "VMkernel": (["ESXi kernel"], "VMware ESXi"),
    }
    for name, (als, target) in curated.items():
        ds.add("kernel", name, target, als, "curated kernel list")


def parse_os(ds):
    text = strip_comments((WIKI / "List_of_operating_systems.wiki").read_text())
    body = lines_between(text, r"^==\s*Proprietary\s*==", r"^==\s*See also\s*==")
    block = {
        "Operating system", "Unix", "Linux", "GNU", "Android (operating system)",
        "Real-time operating system", "Embedded system", "Disk operating system",
        "Network operating system", "Comparison of operating systems", "List of operating systems",
        "Computer", "Server (computing)", "Mainframe computer", "Personal computer",
        "Video game console", "Smartphone", "Tablet computer", "Router (computing)",
        "Microcontroller", "Workstation", "Supercomputer", "Minicomputer",
    }
    skip_depth = None
    for line in body:
        m = re.match(r"^(\*+)", line)
        if not m:
            continue
        depth = len(m.group(1))
        if skip_depth is not None:
            if depth > skip_depth:
                continue
            skip_depth = None
        links = link_pairs(line)
        if not links:
            continue
        target, display = links[0]
        if target in {"Linux", "Android (operating system)", "GNU"}:
            skip_depth = depth
            continue
        if target in block:
            continue
        name = pretty_name(display, target)
        if not name or name.lower() in {"linux", "android", "gnu"}:
            continue
        ds.add("os", name, target, [display] if display != name else [], "List of operating systems")


def parse_hardware(ds):
    text = strip_comments((WIKI / "List_of_computer_hardware_manufacturers.wiki").read_text())
    body = lines_between(text, r"^==\s*Cases\s*==", r"^==\s*See also\s*==")
    block = {
        "Computer case", "Motherboard", "Central processing unit", "Graphics processing unit",
        "Hard disk drive", "Solid-state drive", "Power supply unit", "Random-access memory",
        "Computer cooling", "Computer fan", "Computer keyboard", "Computer mouse", "Webcam",
        "Modem", "Network interface controller", "Sound card", "TV tuner card", "USB flash drive",
        "Image scanner", "Headphones", "Loudspeaker", "Joystick", "Video card", "Computer monitor",
        "Smartglasses", "Virtual reality headset", "Computer hardware", "Fabless manufacturing",
        "ARM architecture", "X86", "RISC-V", "MIPS architecture", "SPARC", "PCI Express",
        "RAID", "USB", "Thunderbolt (interface)", "HDMI", "DisplayPort", "DDR SDRAM",
        "Flash memory", "NAND flash", "CMOS", "BIOS", "UEFI", "ATX", "MicroATX", "Mini-ITX",
    }
    for line in body:
        if not re.match(r"^\*+", line):
            continue
        links = link_pairs(line)
        if not links:
            continue
        target, display = links[0]
        if target in block:
            continue
        name = pretty_name(display, target)
        ds.add("hardware", name, target, [display] if display != name else [], "List of computer hardware manufacturers")


# Curated hosting providers with Wikipedia articles. The category dump is parsed separately.
HOSTING = [
    ("Amazon Web Services", ["AWS"]), ("DigitalOcean", []), ("Hetzner", ["Hetzner Online"]),
    ("OVHcloud", ["OVH"]), ("Rackspace Technology", ["Rackspace"]), ("Linode", ["Akamai Linode"]),
    ("Vultr", []), ("Cloudflare", []), ("Netlify", []), ("Vercel", []), ("GitHub Pages", []),
    ("Cloudways", []), ("SiteGround", []), ("Bluehost", []), ("HostGator", []), ("DreamHost", []),
    ("Hostinger", []), ("GoDaddy", []), ("Namecheap", []), ("IONOS", ["1&1 Ionos"]),
    ("Scaleway", []), ("UpCloud", []), ("Kamatera", []), ("Liquid Web", []), ("A2 Hosting", []),
    ("InMotion Hosting", []), ("GreenGeeks", []), ("Pacific Host", []), ("GlowHost", []),
    ("NearlyFreeSpeech", ["NearlyFreeSpeech.NET"]), ("Krystal Hosting", ["Krystal"]),
    ("Infomaniak", []), ("Gandi", []), ("Bytemark", []), ("UKFast", []), ("Claranet", []),
    ("Media Temple", []), ("WP Engine", []), ("Kinsta", []), ("Fly.io", []), ("Render", []),
    ("Railway", []), ("Heroku", []), ("Platform.sh", []), ("Pantheon", []), ("Acquia", []),
    ("Squarespace", []), ("Wix.com", ["Wix"]), ("Weebly", []), ("Jimdo", []), ("Shopify", []),
    ("WordPress.com", []), ("Tumblr", []), ("Blogger", []), ("Angelfire", []), ("Tripod", []),
    ("GeoCities", []), ("AOL Hometown", []), ("Xoom", []), ("Fasthosts", []), ("123 Reg", []),
    ("Register.com", []), ("Domain.com", []), ("Web.com", []), ("iPage", []), ("HostPapa", []),
    ("Hostway", []), ("HostDime", []), ("Lunavi", []), ("Logicworks", []), ("OpSource", []),
    ("FireHost", []), ("Layered Tech", []), ("SoftLayer", []), ("The Planet Internet Services", []),
    ("Superb Internet", []), ("Servage Hosting", []), ("Steadfast Networks", []), ("VSYS Host", []),
    ("PRQ", []), ("Bahnhof", []), ("Njalla", []), ("1984 Hosting", []), ("Orange Website", []),
    ("FlokiNET", []), ("BuyVM", ["Frantech"]), ("HostHatch", []), ("RamNode", []),
    ("Privex", []), ("Cinfu", []), ("Shinjiru", []), ("Abelohost", []), ("Hostinger", []),
    ("Alibaba Cloud", ["Aliyun"]), ("Tencent Cloud", []), ("IBM Cloud", []), ("Oracle Cloud", []),
    ("Microsoft Azure", ["Azure"]), ("Google Cloud Platform", ["GCP", "Google Cloud"]),
    ("Backblaze", []), ("Wasabi Technologies", ["Wasabi"]), ("iDrive", ["IDrive"]),
    ("Cloudflare Pages", []), ("GitLab Pages", []), ("Codeberg Pages", []), ("Neocities", []),
    ("Nekoweb", []), ("leprd.space", []), ("SDF Public Access UNIX System", ["SDF"]),
    ("Tilde.town", []), ("Ctrl-C Club", []), ("Hashbang", []), ("Freedom Hosting", []),
    ("DDoS-Guard", []), ("EstDomains", []), ("IP Volume", []), ("RightForge", []),
]

for name, aliases in HOSTING:
    pass


def parse_hosting(ds):
    for name, aliases in HOSTING:
        ds.add("hosting", name, name, aliases, "curated web hosting provider list")


def main():
    ds = Dataset()
    parse_browsers(ds)
    parse_languages(ds)
    parse_distros(ds)
    parse_kernels(ds)
    parse_os(ds)
    parse_hardware(ds)
    parse_hosting(ds)
    out = {k: v for k, v in ds.items.items()}
    (ROOT / "data" / "candidates.json").write_text(json.dumps(out, indent=2) + "\n")
    for k, v in out.items():
        print(f"{k:10} {len(v):4}")


if __name__ == "__main__":
    main()
