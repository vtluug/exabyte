#!/usr/bin/env python3
"""Merge candidates, pageview percentiles, and subagent grades into the game data."""
import bisect
import json
import re
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
GRADES = ROOT / "grades"
TIER_POINTS = {1: 10, 2: 15, 3: 30, 4: 60, 5: 85, 6: 100}
TIER_NAMES = {1: "Byte", 2: "Kilobyte", 3: "Megabyte", 4: "Gigabyte", 5: "Terabyte", 6: "Exabyte"}

QUESTIONS = [
    ("browser", "Name a web browser", "Web browser"),
    ("language", "Name a programming language", "Programming language"),
    ("distro", "Name a Linux distro", "Linux distro"),
    ("kernel", "Name a kernel", "Kernel"),
    ("os", "Name a non-Linux-based OS", "Non-Linux OS"),
    ("hardware", "Name a computer hardware manufacturer", "Hardware manufacturer"),
    ("hosting", "Name a web hosting provider", "Web hosting provider"),
]

MANUAL_TOO_CLEVER = {
    "browser": ["Brave", "Tor Browser", "LibreWolf", "Vivaldi", "Opera GX", "Arc"],
    "language": ["Rust", "Haskell", "Brainfuck", "COBOL", "Fortran", "Lisp", "Elixir", "Zig"],
    "distro": ["Arch Linux", "Gentoo", "Kali Linux", "NixOS", "Hannah Montana Linux", "Red Star OS"],
    "kernel": ["GNU Hurd", "GNU Mach", "XNU", "Zircon"],
    "os": ["TempleOS", "Haiku", "ReactOS", "FreeBSD", "Plan 9 from Bell Labs"],
    "hardware": ["Framework", "Raspberry Pi"],
    "hosting": ["GitHub Pages", "Netlify", "Vercel", "Fly.io", "Railway"],
}

MANUAL_ALIASES = {
    "browser": {
        "Google Chrome": ["chrome"], "Firefox": ["mozilla firefox", "ff"],
        "Microsoft Edge": ["edge"], "Internet Explorer": ["ie"], "Opera": ["opera browser"],
        "Safari": ["apple safari"], "Brave": ["brave browser"], "Tor Browser": ["tor"],
        "Chromium": ["chromium browser"], "Vivaldi": ["vivaldi browser"], "Arc": ["arc browser"],
        "GNOME Web": ["epiphany"], "DuckDuckGo Browser": ["duckduckgo"],
    },
    "language": {
        "C": ["ansi c", "c language"], "C++": ["cpp", "c plus plus"], "C#": ["csharp", "c sharp"],
        "F#": ["fsharp", "f sharp"], "JavaScript": ["js"], "TypeScript": ["ts"],
        "Go": ["golang"], "Rust": ["rustlang"], "Python": ["py"], "Ruby": ["rb"],
        "PHP": ["php"], "SQL": ["structured query language"], "Assembly": ["asm"],
        "Visual Basic": ["vb", "vb.net"], "Visual Basic .NET": ["vb.net"],
        "Objective-C": ["objc", "objective c"], "Kotlin": ["kt"], "Swift": ["swiftlang"],
        "Bash": ["bourne again shell"], "PowerShell": ["powershell"], "R": ["r language"],
        "Rocq": ["coq"], "Coq": ["rocq"], "Brainfuck": ["brainfuck", "bf"], "CUDA": ["cuda"],
    },
    "distro": {
        "Ubuntu": ["ubuntu linux"], "Debian": ["debian linux"], "Arch Linux": ["arch"],
        "Fedora Linux": ["fedora"], "Linux Mint": ["mint"], "openSUSE": ["suse"],
        "Red Hat Enterprise Linux": ["rhel", "red hat"], "CentOS": ["centos linux"],
        "Alpine Linux": ["alpine"], "NixOS": ["nix os"], "Gentoo": ["gentoo linux"],
        "Slackware": ["slackware linux"], "Kali Linux": ["kali"], "Pop!_OS": ["pop os", "popos"],
        "elementary OS": ["elementary"], "Zorin OS": ["zorin"], "MX Linux": ["mx"],
        "EndeavourOS": ["endeavour"], "Raspberry Pi OS": ["raspbian", "raspberry pi"],
        "SteamOS": ["steam os"], "Tails": ["tails os"], "Qubes OS": ["qubes"],
        "Puppy Linux": ["puppy"], "Tiny Core Linux": ["tinycore"], "Damn Small Linux": ["dsl"],
        "Hannah Montana Linux": ["hannah montana"], "Red Star OS": ["red star"],
    },
    "kernel": {
        "Linux": ["linux kernel"], "Windows NT": ["nt", "nt kernel", "windows nt kernel"],
        "XNU": ["darwin kernel"], "Zircon": ["zircon kernel", "fuchsia os kernel"], "GNU Hurd": ["hurd"],
        "GNU Mach": ["gnu mach microkernel"], "seL4": ["sel4"], "MINIX 3": ["minix"], "QNX": ["qnx neutrino"],
        "FreeBSD": ["freebsd kernel"], "NetBSD": ["netbsd kernel"], "OpenBSD": ["openbsd kernel"],
        "DragonFly BSD": ["dragonfly"], "Solaris": ["solaris kernel"], "illumos": ["illumos kernel"],
        "Plan 9": ["plan 9 kernel"], "Inferno": ["inferno kernel"], "Haiku kernel": ["haiku"],
    },
    "os": {
        "macOS": ["mac os", "mac os x", "os x", "osx"],
        "Microsoft Windows": ["windows"], "Windows NT": ["windows nt"],
        "FreeBSD": ["free bsd"], "OpenBSD": ["open bsd"], "NetBSD": ["net bsd"],
        "DragonFly BSD": ["dragonfly"], "TempleOS": ["temple os"], "ReactOS": ["react os"],
        "Haiku": ["haiku os"], "Fuchsia": ["fuchsia os"], "Plan 9 from Bell Labs": ["plan 9"],
        "Solaris": ["oracle solaris"], "illumos": ["illumos"], "Redox": ["redox os"],
        "SerenityOS": ["serenity os"], "KolibriOS": ["kolibri"], "MenuetOS": ["menuet"],
        "RISC OS": ["risc os"], "AmigaOS": ["amiga os"], "MorphOS": ["morph os"],
    },
    "hardware": {
        "Advanced Micro Devices": ["amd"], "Micro-Star International": ["msi"],
        "Gigabyte Technology": ["gigabyte"], "ASRock": ["asrock"], "Asus": ["asus"],
        "Nvidia": ["nvidia"], "Intel": ["intel"], "Apple Inc.": ["apple"],
        "Samsung Electronics": ["samsung"], "Western Digital": ["wd"],
        "Seagate Technology": ["seagate"], "Hewlett-Packard": ["hp", "hewlett packard"],
        "Hewlett Packard Enterprise": ["hpe"], "Lenovo": ["lenovo"], "Dell": ["dell"],
        "Advanced Micro Devices": ["amd"], "Arm Ltd.": ["arm"], "Qualcomm": ["qualcomm"],
        "Texas Instruments": ["ti"], "Fujitsu": ["fujitsu"], "Toshiba": ["toshiba"],
        "Corsair Gaming": ["corsair"], "Cooler Master": ["coolermaster"],
        "Fractal Design": ["fractal"], "Lian Li": ["lianli"], "be quiet!": ["bequiet"],
    },
    "hosting": {
        "Amazon Web Services": ["aws"], "Google Cloud Platform": ["gcp", "google cloud"],
        "Microsoft Azure": ["azure"], "DigitalOcean": ["do", "digital ocean"],
        "OVHcloud": ["ovh"], "Rackspace Technology": ["rackspace"], "Linode": ["akamai linode"],
        "NearlyFreeSpeech": ["nearlyfreespeech.net", "nfs"], "Krystal Hosting": ["krystal"],
        "GitHub Pages": ["gh pages"], "Cloudflare Pages": ["cf pages"], "Wix.com": ["wix"],
        "WordPress.com": ["wordpress"], "IONOS": ["1&1", "1and1"], "Namecheap": ["namecheap"],
        "BuyVM": ["frantech"], "1984 Hosting": ["1984"], "Orange Website": ["orangewebsite"],
        "SDF Public Access UNIX System": ["sdf"], "Tilde.town": ["tilde town"],
    },
}

CURATED_ADDITIONS = {
    "browser": [
        {
            "name": "DuckDuckGo Private Browser",
            "wiki": None,
            "aliases": ["duckduckgo browser", "duckduckgo"],
            "views": 0,
            "desc": "DuckDuckGo Private Browser is a privacy-focused browser from DuckDuckGo, available on desktop and mobile.",
            "manual_tier": 3,
        },
        {
            "name": "JioPages",
            "wiki": None,
            "aliases": ["jio pages"],
            "views": 0,
            "desc": "JioPages is a Chromium-based web browser developed by Reliance Jio for Android and Android TV.",
            "manual_tier": 4,
        },
        {
            "name": "Orion",
            "wiki": None,
            "aliases": ["orion browser"],
            "views": 0,
            "desc": "Orion is a WebKit-based web browser developed by Kagi for macOS, iOS, and Linux.",
            "manual_tier": 4,
        },
        {
            "name": "Skyfire",
            "wiki": None,
            "aliases": ["skyfire browser"],
            "views": 0,
            "desc": "Skyfire was a mobile web browser known for server-side video rendering, popular on early smartphones.",
            "manual_tier": 6,
        },
        {
            "name": "SpaceTime",
            "wiki": None,
            "aliases": ["spacetime browser"],
            "views": 0,
            "desc": "SpaceTime was an experimental 3D tabbed browser interface for Windows.",
            "manual_tier": 6,
        },
        {
            "name": "Spyglass Mosaic",
            "wiki": None,
            "aliases": ["spyglass"],
            "views": 0,
            "desc": "Spyglass Mosaic was a licensed commercial version of the NCSA Mosaic web browser.",
            "manual_tier": 6,
        },
    ],
    "language": [
        {
            "name": "Brainfuck",
            "wiki": None,
            "aliases": ["brainfuck", "bf"],
            "views": 0,
            "desc": "Brainfuck is an esoteric programming language created in 1993 by Urban Müller, designed to be minimal and Turing-complete.",
            "manual_tier": 2,
        },
        {
            "name": "CUDA",
            "wiki": None,
            "aliases": ["cuda"],
            "views": 0,
            "desc": "CUDA is Nvidia's parallel computing platform and programming model, with C/C++-like language extensions for GPUs.",
            "manual_tier": 3,
        },
        {
            "name": "F*",
            "wiki": None,
            "aliases": ["fstar", "f star"],
            "views": 0,
            "desc": "F* is a functional programming language and proof assistant developed by Microsoft Research and Inria.",
            "manual_tier": 6,
        },
        {
            "name": "PL/I",
            "wiki": None,
            "aliases": ["pli", "pl 1"],
            "views": 0,
            "desc": "PL/I is a procedural, imperative programming language developed by IBM in the 1960s for scientific and business applications.",
            "manual_tier": 3,
        },
        {
            "name": "Isabelle",
            "wiki": None,
            "aliases": ["isabelle proof assistant"],
            "views": 0,
            "desc": "Isabelle is a generic proof assistant and interactive theorem prover with a functional programming language.",
            "manual_tier": 5,
        },
        {
            "name": "Flamingo",
            "wiki": None,
            "aliases": ["flamingo language", "flamingo lang"],
            "views": 0,
            "url": "https://github.com/inobulles/flamingo",
            "desc": "Flamingo is a small scripting language for the AQUA build system, implemented in C with a Tree-sitter grammar. It is intentionally non-Turing-complete.",
            "manual_tier": 6,
        },
        {
            "name": "Jank",
            "wiki": None,
            "aliases": ["jank lang", "jank language", "jank-lang"],
            "views": 0,
            "url": "https://jank-lang.org/",
            "desc": "jank is a native Clojure dialect that compiles to C++ and provides deep C++ interop, built on LLVM with a Clang-based JIT.",
            "manual_tier": 6,
        },
    ],
    "kernel": [
        {
            "name": "Fuchsia kernel",
            "wiki": None,
            "aliases": ["fuchsia", "fuchsia os kernel"],
            "views": 0,
            "url": "https://fuchsia.dev/fuchsia-src/concepts/kernel",
            "desc": "The Fuchsia kernel is Zircon, a microkernel that underpins Google's Fuchsia operating system.",
            "manual_tier": 2,
        },
    ],
    "hardware": [
        {
            "name": "System76",
            "wiki": "System76",
            "page_title": "System76",
            "aliases": ["system 76", "system76 inc"],
            "views": 4810,
            "url": "https://system76.com",
            "desc": "System76, Inc. is an American computer manufacturer based in Denver, Colorado, selling Linux laptops, desktops, and servers with Ubuntu or Pop!_OS preinstalled.",
            "manual_tier": 3,
        },
    ],
    "hosting": [
        {
            "name": "Firebase Hosting",
            "wiki": None,
            "aliases": ["firebase"],
            "views": 0,
            "desc": "Firebase Hosting is Google's managed web hosting service for static and server-rendered web apps.",
            "manual_tier": 3,
        },
    ],
    "distro": [
        {
            "name": "Hannah Montana Linux",
            "wiki": None,
            "aliases": ["hannah montana", "hannah montana linux"],
            "views": 0,
            "desc": "A long-running meme Linux distribution themed around Hannah Montana, originally based on Kubuntu.",
        },
    ],
}

MANUAL_INVALID = {
    "browser": [
        (["google", "mozilla", "microsoft", "apple", "opera software"], "That is a company, not a browser. Name an actual browser."),
        (["html", "css", "javascript", "http", "https", "ftp", "internet", "world wide web"], "That is a web technology, not a browser."),
        (["linux", "windows", "macos", "ubuntu", "android", "ios"], "That is an operating system, not a browser."),
        (["baidu"], "Baidu is a company; its browser is Baidu Browser."),
    ],
    "language": [
        (["html", "css", "xml", "json", "yaml", "markdown", "svg", "http"], "That is a markup or data format, not a programming language."),
        (["linux", "windows", "macos", "ubuntu", "debian", "android"], "That is an operating system, not a programming language."),
    ],
    "distro": [
        (["linux", "gnu", "unix", "kernel"], "That is a kernel or family, not a Linux distribution."),
        (["windows", "macos", "ios", "android", "chromeos", "freebsd", "openbsd"], "That is not a Linux distribution."),
        (["ubuntu studio", "kubuntu", "xubuntu", "lubuntu"], "Those are Ubuntu flavours — valid, but try the base name or another distro."),
    ],
    "kernel": [
        (["unix", "gnu", "posix"], "That is a family or standard, not a specific kernel."),
        (["ubuntu", "debian", "fedora", "arch linux", "linux mint", "gentoo", "opensuse", "android", "chromeos"], "That is an operating system or distribution, not a kernel."),
        (["windows", "macos", "ios", "freebsd", "openbsd", "netbsd", "darwin"], "Name the kernel itself, not the operating system."),
        (["systemd", "grub", "bash", "zsh", "bios", "uefi", "shell"], "That is not a kernel."),
    ],
    "os": [
        (["linux", "gnu", "unix"], "That is not a specific non-Linux operating system."),
        (["ubuntu", "debian", "fedora", "arch linux", "linux mint", "gentoo", "opensuse", "kali linux", "android", "chromeos", "steamos", "tails", "alpine linux", "nixos", "manjaro", "raspberry pi os", "centos", "rocky linux", "alma linux", "elementary os", "pop os", "zorin os"], "That is Linux-based, so it does not count here."),
    ],
    "hardware": [
        (["linux", "windows", "macos", "ubuntu", "debian", "android"], "That is software, not a hardware manufacturer."),
        (["nvidia drivers", "amd drivers", "intel drivers"], "That is a driver or product line, not a manufacturer."),
    ],
    "hosting": [
        (["wordpress", "linux", "windows", "ubuntu", "apache", "nginx", "plesk", "cpanel"], "That is software, not a hosting provider."),
        (["google", "microsoft", "amazon", "apple"], "Name the cloud/hosting arm, not the parent company."),
        (["github"], "GitHub is a code host; GitHub Pages is the web-hosting product."),
        (["cloudflare"], "Cloudflare is primarily a CDN/security company; try Cloudflare Pages for its hosting product."),
    ],
}


def norm(value):
    x = str(value or "").lower()
    x = unicodedata.normalize("NFD", x)
    x = "".join(c for c in x if unicodedata.category(c) != "Mn")
    x = x.replace("c++", " cpp ").replace("c#", " csharp ").replace("f#", " fsharp ")
    x = x.replace("q#", " qsharp ").replace("j#", " jsharp ").replace("j++", " jpp ").replace("c--", " cminusminus ")
    x = x.replace("c*", " cstar ").replace("f*", " fstar ").replace("a+", " aplus ").replace("&", " and ")
    x = re.sub(r"['’`]", "", x)
    x = re.sub(r"[^a-z0-9]+", " ", x).strip()
    words = x.split()
    if len(words) == 1 and words[0] == "a":
        return "a"
    return " ".join(w for w in words if w not in {"a", "an", "the"})


def load_input_names():
    mapping = {}
    for path in sorted(GRADES.glob("input-*.json")):
        try:
            data = json.loads(path.read_text())
        except Exception:
            continue
        for c in data.get("categories", []):
            cat = c.get("category")
            if not cat:
                continue
            mapping.setdefault(cat, {})
            for it in c.get("items", []):
                mapping[cat][it["id"]] = it["name"]
    return mapping


def load_grades():
    input_names = load_input_names()
    merged = {}
    for path in sorted(GRADES.glob("out-*.json")):
        try:
            data = json.loads(path.read_text())
        except Exception as e:
            print(f"skip {path.name}: {e}")
            continue
        cat = data.get("category")
        if not cat:
            print(f"skip {path.name}: no category")
            continue
        slot = merged.setdefault(cat, {
            "grades": {}, "grades_by_name": {},
            "remove": set(), "remove_names": set(),
            "aliases": {}, "aliases_by_name": {},
            "too_clever": set(), "too_clever_names": set(),
            "invalid": [],
        })
        names = input_names.get(cat, {})
        for k, v in (data.get("grades") or {}).items():
            k = str(k)
            try:
                v = int(v)
            except Exception:
                continue
            if not v:
                continue
            name = names.get(k)
            if name:
                slot["grades_by_name"][norm(name)] = v
            else:
                slot["grades"][k] = v
        for k in data.get("remove") or []:
            k = str(k)
            name = names.get(k)
            if name:
                slot["remove_names"].add(norm(name))
            else:
                slot["remove"].add(k)
        for k, v in (data.get("aliases") or {}).items():
            k = str(k)
            vals = v if isinstance(v, list) else [v]
            name = names.get(k)
            if name:
                slot["aliases_by_name"].setdefault(norm(name), []).extend(vals)
            else:
                slot["aliases"].setdefault(k, []).extend(vals)
        for k in data.get("too_clever") or []:
            k = str(k)
            name = names.get(k)
            if name:
                slot["too_clever_names"].add(norm(name))
            else:
                slot["too_clever"].add(k)
        slot["invalid"].extend(data.get("invalid") or [])
    return merged


def pct_tier(views, sorted_views):
    positive = [v for v in sorted_views if v > 0]
    if views <= 0 or not positive:
        return 6
    p = bisect.bisect_right(positive, views) / len(positive)
    if p >= 0.90:
        return 1
    if p >= 0.72:
        return 3
    if p >= 0.45:
        return 4
    if p >= 0.15:
        return 5
    return 6


def is_linux_based(item, distro_names):
    name = item["name"].lower()
    desc = (item.get("desc") or "").lower()
    if name in distro_names:
        return True
    if "linux" in name or "android" in name:
        return True
    for hint in ("linux distribution", "linux-based", "linux based", "linux kernel", "android", "chromeos", "steamos", "openwrt", "dd-wrt", "postmarketos", "sailfish os", "tizen", "webos"):
        if hint in desc:
            return True
    return False


PLANKTON = {
    "browser": {"firefox", "google chrome", "microsoft edge", "internet explorer", "safari", "opera", "chromium"},
    "language": {"c", "cpp", "csharp", "java", "javascript", "python", "php", "ruby", "go", "typescript", "swift", "sql", "kotlin", "bash", "assembly", "perl", "r", "scala", "lua", "matlab", "objective c", "visual basic"},
    "distro": {"ubuntu", "debian", "fedora", "linux mint", "manjaro", "centos", "red hat enterprise linux", "opensuse", "alpine linux", "pop os", "zorin os", "elementary os", "slackware", "arch linux", "kali linux"},
    "kernel": {"linux", "windows nt", "freebsd", "openbsd", "netbsd"},
    "os": {"windows", "macos", "ios", "ipados", "watchos", "tvos", "visionos", "freebsd", "netbsd", "openbsd", "solaris", "dos", "ms dos", "darwin"},
    "hardware": {"amd", "intel", "nvidia", "apple", "asus", "dell", "hewlett packard", "lenovo", "samsung", "sony", "microsoft", "ibm", "cisco", "toshiba", "western digital", "seagate technology", "gigabyte technology", "msi", "acer", "broadcom", "huawei", "qualcomm"},
    "hosting": {"amazon web services", "microsoft azure", "google cloud platform", "cloudflare", "godaddy", "digitalocean", "hostgator", "bluehost", "namecheap", "hetzner", "ovhcloud", "rackspace technology", "linode", "vultr"},
}

NON_HOSTING = {"shopify", "tumblr", "wix com", "blogger", "squarespace", "weebly", "jimdo", "wordpress com", "idrive", "wasabi technologies"}

NON_OS = {
    "xerox", "unix like", "mac", "apple ii", "apple tv", "iphone", "ipad",
    "apple watch", "ipod", "apple vision pro", "apple network server", "hitachi",
    "buran", "azumanga daioh", "cambridge ring", "cambridge cap computer",
    "corvus concept", "datapoint", "datapoint 2200", "elxsi", "flex machine",
    "iriver clix", "lancom systems", "lisp machines inc", "mai basic four",
    "drivenets", "deskmate", "graphics environment manager", "color basic",
    "list of wireless router firmware projects", "wombat",
}


def looks_like_nonbrowser(item):
    desc = (item.get("desc") or "").strip()
    if not desc:
        return False
    first = desc[:240].lower()
    if "browser" in first:
        return False
    return any(x in first for x in ("software company", "technology company", "search engine", "subsidiary", "conglomerate"))


def looks_like_hardware(item):
    desc = (item.get("desc") or "").lower()
    if not desc:
        return False
    if "operating system" in desc or "system software" in desc or "firmware" in desc or "os" in desc.split():
        return False
    return any(x in desc for x in ("smartphone", "tablet", "home computer", "personal computer", "line of", "video game console", "smartwatch", "media player", "single-board computer", "microcontroller", "microprocessor", "computer case"))


def direct_views(item):
    """True when the pageview page is the candidate itself, not a redirect to a broader topic."""
    title = item.get("page_title") or ""
    if not title:
        return False
    nn = norm(item["name"])
    nt = norm(title)
    if not nn or not nt:
        return False
    if len(nn) <= 2:
        return nt == nn or nt.startswith(nn + " ")
    cn = nn.replace(" ", "")
    ct = nt.replace(" ", "")
    return nn in nt or nt in nn or cn in ct or ct in cn


def trim_desc(desc):
    desc = re.sub(r"\s+", " ", desc or "").strip()
    if len(desc) <= 320:
        return desc
    cut = desc[:320]
    end = max(cut.rfind(". "), cut.rfind("; "), cut.rfind(", "))
    return (cut[: end + 1] if end > 120 else cut).strip()


def auto_aliases(item, cat):
    name = item["name"]
    out = []
    if cat == "distro":
        for pattern in (r"\s+GNU/Linux-libre$", r"\s+GNU/Linux$", r"\s+Linux$", r"\s+OS$"):
            v = re.sub(pattern, "", name, flags=re.I).strip()
            if v and v != name:
                out.append(v)
    elif cat == "os":
        for pattern in (r"\s+OS$", r"\s+Operating System$"):
            v = re.sub(pattern, "", name, flags=re.I).strip()
            if v and v != name:
                out.append(v)
        if name == "macOS":
            out += ["mac os", "mac os x", "os x", "osx"]
    elif cat == "kernel":
        v = re.sub(r"\s+kernel$", "", name, flags=re.I).strip()
        if v != name:
            out.append(v)
        if not re.search(r"\bkernel\b", name, re.I):
            out.append(name + " kernel")
    elif cat == "hardware":
        for pattern in (r",?\s+Inc\.?$", r",?\s+Corporation$", r",?\s+Corp\.?$", r",?\s+Ltd\.?$", r",?\s+Limited$", r",?\s+Technologies$", r",?\s+Technology$", r",?\s+Electronics$", r",?\s+Group$", r",?\s+Company$", r",?\s+GmbH$", r",?\s+AG$", r",?\s+PLC$"):
            v = re.sub(pattern, "", name, flags=re.I).strip()
            if v and v != name:
                out.append(v)
    elif cat == "hosting":
        for pattern in (r"\s+Hosting$", r"\s+Cloud$", r"\s+Technologies$", r",?\s+Inc\.?$", r",?\s+LLC$", r",?\s+Ltd\.?$", r"\s+Services$"):
            v = re.sub(pattern, "", name, flags=re.I).strip()
            if v and v != name:
                out.append(v)
    elif cat == "browser":
        v = re.sub(r"\s+Browser$", "", name, flags=re.I).strip()
        if v and v != name:
            out.append(v)
    return out


def merge_aliases(item, cat, grade_aliases):
    aliases = []
    for a in (item.get("aliases") or []) + (grade_aliases or []) + (MANUAL_ALIASES.get(cat, {}).get(item["name"]) or []) + auto_aliases(item, cat):
        a = re.sub(r"\s+", " ", str(a)).strip()
        if not a or a.lower() == item["name"].lower():
            continue
        if a.lower() not in {x.lower() for x in aliases}:
            aliases.append(a)
    return aliases[:18]


def rebalance_tiers(items):
    """Calibrate the final spread within a prompt.

    Pageviews supply the objective obscurity signal; the editorial grade breaks
    ties and corrects redirects/missing data. The rarest ~10% become 100-point
    answers, the next ~28% 85-point, and so on. Traps and hand-placed items are
    left alone.
    """
    fixed = [it for it in items if it.get("trap") or it.get("manual_tier")]
    pool = [it for it in items if not (it.get("trap") or it.get("manual_tier"))]
    if not pool:
        return
    positive = sorted((it.get("views") or 0) for it in pool if (it.get("views") or 0) > 0)
    for it in pool:
        views = it.get("views") or 0
        if views > 0 and positive:
            p = bisect.bisect_right(positive, views) / len(positive)
            pv = 1 - p
        else:
            pv = 0.5
        g = it.get("grader_tier") or it.get("base_tier") or 4
        gr = max(0.0, min(1.0, (g - 1) / 5))
        it["_rarity"] = 0.55 * pv + 0.45 * gr
    pool.sort(key=lambda x: (-x["_rarity"], x["name"].lower()))
    n = len(pool)
    counts = {
        6: round(n * 0.10),
        5: round(n * 0.28),
        4: round(n * 0.32),
        3: round(n * 0.20),
    }
    counts[1] = max(0, n - sum(counts.values()))
    order = []
    for tier in (6, 5, 4, 3, 1):
        order.extend([tier] * counts[tier])
    order.extend([3] * (n - len(order)))
    for it, tier in zip(pool, order):
        it["tier"] = tier
        it["points"] = TIER_POINTS[tier]
        it.pop("_rarity", None)


def main():
    cats = json.loads((DATA / "candidates_enriched.json").read_text())
    for cat, extras in CURATED_ADDITIONS.items():
        for i, extra in enumerate(extras, 1):
            cats[cat].append({
                "id": f"{cat}-curated-{i}",
                "name": extra["name"],
                "wiki": extra.get("wiki"),
                "aliases": extra.get("aliases", []),
                "source": "curated",
                "views": extra.get("views", 0),
                "desc": extra.get("desc", ""),
                "page_title": extra.get("page_title"),
                "exists": True,
                "views_known": False,
                "manual_tier": extra.get("manual_tier"),
                "url": extra.get("url"),
            })
    grades = load_grades()
    distro_names = {x["name"].lower() for x in cats["distro"]}
    distro_names |= {a.lower() for x in cats["distro"] for a in x.get("aliases", [])}

    questions = []
    total_answers = 0
    for cat, prompt, short in QUESTIONS:
        g = grades.get(cat, {
            "grades": {}, "grades_by_name": {}, "remove": set(), "remove_names": set(),
            "aliases": {}, "aliases_by_name": {}, "too_clever": set(), "too_clever_names": set(),
            "invalid": [],
        })
        items = []
        for it in cats[cat]:
            if it["id"] in g["remove"] or norm(it["name"]) in g["remove_names"]:
                continue
            if cat == "os" and (is_linux_based(it, distro_names) or looks_like_hardware(it)):
                continue
            if cat == "browser" and looks_like_nonbrowser(it):
                continue
            if cat == "os" and norm(it["name"]) in NON_OS:
                continue
            if cat == "hosting" and norm(it["name"]) in NON_HOSTING:
                continue
            if cat == "hosting" and not it.get("exists") and norm(it["name"]) not in g["grades_by_name"] and str(it["id"]) not in g["grades"]:
                continue
            it = dict(it)
            grade_aliases = (g["aliases_by_name"].get(norm(it["name"]))
                             or g["aliases"].get(it["id"])
                             or g["aliases"].get(it["name"]) or [])
            it["aliases"] = merge_aliases(it, cat, grade_aliases)
            items.append(it)

        if not items:
            continue
        deduped = {}
        for it in items:
            key = norm(it["name"])
            if key not in deduped or (it.get("manual_tier") and not deduped[key].get("manual_tier")):
                deduped[key] = it
        items = list(deduped.values())
        for it in items:
            if (it.get("views") or 0) > 0 and not direct_views(it):
                it["views"] = 0
                it["views_known"] = False
                it["desc"] = ""
        sorted_views = sorted((x.get("views") or 0) for x in items)
        for it in items:
            views = it.get("views") or 0
            if views > 0:
                base = pct_tier(views, sorted_views)
            elif it.get("views_known"):
                base = 6
            else:
                base = 4
            grade = g["grades_by_name"].get(norm(it["name"])) or g["grades"].get(str(it["id"]))
            if grade:
                if base == 6 and grade <= 4:
                    final = grade
                elif abs(base - grade) >= 2:
                    final = grade
                else:
                    final = round((base + grade) / 2)
            else:
                final = base
            final = max(1, min(6, final))
            if it.get("manual_tier"):
                final = int(it["manual_tier"])
            it["base_tier"] = base
            it["grader_tier"] = grade
            it["tier"] = final
            it["trap"] = (it["name"] in MANUAL_TOO_CLEVER.get(cat, [])
                          or norm(it["name"]) in g["too_clever_names"]
                          or str(it["id"]) in g["too_clever"])
            if it["trap"]:
                it["tier"] = 2
            it["points"] = TIER_POINTS[it["tier"]]
            it["desc"] = trim_desc(it.get("desc"))
            it.pop("exists", None)
            it.pop("views_known", None)
            it.pop("pageid", None)

        # Drop aliases that duplicate another answer's canonical name, and
        # resolve alias-vs-alias collisions in favour of the better-known item.
        canonical = {norm(it["name"]): it for it in items}
        alias_owner = {}
        for it in items:
            kept = []
            for alias in it["aliases"]:
                key = norm(alias)
                if not key or key == norm(it["name"]):
                    continue
                other = canonical.get(key)
                if other is not None and other is not it:
                    continue
                owner = alias_owner.get(key)
                if owner is not None and owner is not it:
                    if (it.get("views") or 0) > (owner.get("views") or 0):
                        owner["aliases"] = [x for x in owner["aliases"] if norm(x) != key]
                        alias_owner[key] = it
                    else:
                        continue
                alias_owner[key] = it
                kept.append(alias)
            it["aliases"] = kept

        rebalance_tiers(items)
        for it in items:
            if it["tier"] == 1 and not it.get("trap") and norm(it["name"]) not in PLANKTON.get(cat, set()):
                it["tier"] = 3
                it["points"] = TIER_POINTS[3]
        for it in items:
            it.pop("base_tier", None)
            it.pop("grader_tier", None)
            it.pop("manual_tier", None)
        items.sort(key=lambda x: (x["tier"], x["name"].lower()))
        valid_keys = set()
        for it in items:
            for v in [it["name"]] + it["aliases"]:
                valid_keys.add(norm(v))

        invalid = []
        seen_invalid = set()
        for matches, message in MANUAL_INVALID.get(cat, []):
            kept = []
            for m in matches:
                key = norm(m)
                if key in valid_keys or key in seen_invalid:
                    continue
                seen_invalid.add(key)
                kept.append(m)
            if kept:
                invalid.append({"match": kept, "message": message})
        for rule in g["invalid"]:
            kept = []
            for m in rule.get("match", []):
                key = norm(m)
                if key in valid_keys or key in seen_invalid:
                    continue
                seen_invalid.add(key)
                kept.append(m)
            if kept:
                invalid.append({"match": kept, "message": rule.get("message") or "That does not count for this prompt."})

        total_answers += len(items)
        questions.append({
            "id": cat,
            "prompt": prompt,
            "short": short,
            "answers": items,
            "invalid": invalid,
        })
        counts = {t: sum(1 for x in items if x["tier"] == t) for t in TIER_POINTS}
        print(f"{cat:10} {len(items):4} answers  tiers {counts}")

    extra_path = DATA / "extra_questions.json"
    if extra_path.exists():
        extra = json.loads(extra_path.read_text())
        extra_questions = extra.get("questions", [])
        questions.extend(extra_questions)
        total_answers += sum(len(q.get("answers", [])) for q in extra_questions)
        print(f"merged {len(extra_questions)} extra prompts ({sum(len(q.get('answers', [])) for q in extra_questions)} answers)")

    out = {
        "meta": {
            "generated": date.today().isoformat(),
            "method": "Wikipedia 60-day pageviews + independent editorial grading",
            "answerCount": total_answers,
            "promptCount": len(questions),
            "tiers": {str(k): {"name": v, "points": TIER_POINTS[k], "depth": TIER_POINTS[k] * 10} for k, v in TIER_NAMES.items()},
        },
        "questions": questions,
    }
    (DATA / "questions.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote data/questions.json with {total_answers} answers")


if __name__ == "__main__":
    main()
