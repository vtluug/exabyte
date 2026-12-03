#!/usr/bin/env python3
"""Add more options to security, hardware, systems, and desktop prompts."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from add_options_common import add_entries  # noqa: E402

CYBERCRIME = [
    {"name": "APT10", "aliases": ["menuPass", "Stone Panda"], "tier": 4, "desc": "APT10 is a Chinese state-linked espionage group also tracked as menuPass and Stone Panda.", "wiki": "APT10"},
    {"name": "APT27", "aliases": ["Emissary Panda", "Lucky Mouse"], "tier": 4, "desc": "APT27 is a Chinese state-linked group also known as Emissary Panda and Lucky Mouse.", "wiki": "APT27"},
    {"name": "APT32", "aliases": ["OceanLotus"], "tier": 4, "desc": "APT32, or OceanLotus, is a Vietnam-linked group known for espionage and malware campaigns.", "wiki": "APT32"},
    {"name": "APT33", "aliases": ["Elfin", "Peach Sandstorm"], "tier": 4, "desc": "APT33, or Elfin, is an Iranian state-linked group targeting aerospace and energy.", "wiki": "APT33"},
    {"name": "APT34", "aliases": ["OilRig", "Helix Kitten"], "tier": 4, "desc": "APT34, or OilRig, is an Iranian state-linked group known for espionage and DNS tunneling.", "wiki": "APT34"},
    {"name": "APT37", "aliases": ["ScarCruft", "Ricochet Chollima"], "tier": 4, "desc": "APT37, or ScarCruft, is a North Korean group targeting journalists and defectors.", "wiki": "APT37"},
    {"name": "APT38", "aliases": ["TraderTraitor"], "tier": 5, "desc": "APT38 is a North Korean financial threat group linked to Lazarus and SWIFT bank heists.", "wiki": "APT38"},
    {"name": "APT40", "aliases": ["Leviathan", "TEMP.Periscope"], "tier": 4, "desc": "APT40, or Leviathan, is a Chinese state-linked naval espionage group.", "wiki": "APT40"},
    {"name": "Andariel", "aliases": ["Andariel Group"], "tier": 4, "desc": "Andariel is a North Korean Lazarus subgroup associated with ransomware and bank attacks."},
    {"name": "BlueNoroff", "aliases": ["BlueNoroff Group"], "tier": 4, "desc": "BlueNoroff is the financial-crime subgroup of the Lazarus Group."},
    {"name": "Silent Chollima", "aliases": ["SilentChollima"], "tier": 5, "desc": "Silent Chollima is a North Korean group targeting cryptocurrency and financial organizations."},
    {"name": "Fox Kitten", "aliases": ["Pioneer Kitten"], "tier": 5, "desc": "Fox Kitten is an Iranian group known for exploiting VPN and remote-access vulnerabilities."},
    {"name": "Volt Typhoon", "aliases": ["Vanguard Panda"], "tier": 4, "desc": "Volt Typhoon is a Chinese state-linked group targeting critical infrastructure with living-off-the-land techniques."},
    {"name": "Salt Typhoon", "aliases": ["GhostEmperor", "Earth Estries"], "tier": 4, "desc": "Salt Typhoon is a Chinese state-linked group linked to telecom network intrusions."},
    {"name": "Flax Typhoon", "aliases": ["Ethereal Panda"], "tier": 5, "desc": "Flax Typhoon is a Chinese state-linked group targeting Taiwan and other organizations."},
]

CPU = [
    {"name": "Intel 4004", "aliases": ["4004"], "tier": 4, "desc": "The Intel 4004 was the first commercially available microprocessor, released in 1971."},
    {"name": "Intel 8008", "aliases": ["8008"], "tier": 5, "desc": "The Intel 8008 was an early 8-bit microprocessor and the predecessor of the 8080."},
    {"name": "Intel 8080", "aliases": ["8080"], "tier": 3, "desc": "The Intel 8080 is an 8-bit microprocessor that powered early personal computers and CP/M systems."},
    {"name": "Intel 8085", "aliases": ["8085"], "tier": 5, "desc": "The Intel 8085 is an 8-bit microprocessor compatible with the 8080 with integrated clock and bus control."},
    {"name": "Intel 8086", "aliases": ["8086"], "tier": 3, "desc": "The Intel 8086 is the 16-bit microprocessor that introduced the x86 architecture."},
    {"name": "Intel 80286", "aliases": ["80286", "286"], "tier": 4, "desc": "The Intel 80286 is a 16-bit x86 microprocessor with protected mode, used in IBM PC/AT compatibles."},
    {"name": "Intel 80486", "aliases": ["80486", "486"], "tier": 4, "desc": "The Intel 80486 is a 32-bit x86 microprocessor with an integrated FPU and cache."},
    {"name": "Pentium", "aliases": ["i586", "P5"], "tier": 2, "desc": "Pentium is Intel's fifth-generation x86 microprocessor family, introduced in 1993."},
    {"name": "Motorola 6800", "aliases": ["6800"], "tier": 5, "desc": "The Motorola 6800 is an 8-bit microprocessor from 1974 and the ancestor of the 6809."},
    {"name": "Motorola 6809", "aliases": ["6809"], "tier": 5, "desc": "The Motorola 6809 is an 8-bit microprocessor with a orthogonal instruction set, used in the TRS-80 Color Computer."},
    {"name": "WDC 65816", "aliases": ["65816", "65C816"], "tier": 5, "desc": "The WDC 65816 is a 16-bit extension of the 6502, used in the Apple IIGS and Super Nintendo."},
    {"name": "Zilog Z8000", "aliases": ["Z8000"], "tier": 6, "desc": "The Zilog Z8000 is a 16-bit microprocessor family from 1979."},
    {"name": "SPARC64", "aliases": ["sparc64"], "tier": 4, "desc": "SPARC64 is the 64-bit implementation of Sun's SPARC architecture, used in later Sun and Fujitsu servers."},
    {"name": "POWER9", "aliases": ["power9"], "tier": 4, "desc": "POWER9 is IBM's ninth-generation POWER architecture, used in Power Systems and Summit-class supercomputers."},
    {"name": "POWER10", "aliases": ["power10"], "tier": 5, "desc": "POWER10 is IBM's successor to POWER9, focused on enterprise AI and hybrid cloud workloads."},
    {"name": "RV32", "aliases": ["rv32i"], "tier": 5, "desc": "RV32 is the 32-bit variant of the RISC-V instruction set architecture."},
    {"name": "RV64", "aliases": ["rv64i"], "tier": 5, "desc": "RV64 is the 64-bit variant of the RISC-V instruction set architecture."},
    {"name": "RCA 1802", "aliases": ["COSMAC", "1802"], "tier": 5, "desc": "The RCA 1802, or COSMAC, is an early 8-bit microprocessor used in spacecraft and hobby computers."},
]

PROTOCOL = [
    {"name": "Aspera", "aliases": ["FASP", "fasp protocol"], "tier": 4, "desc": "Aspera is a high-speed file transfer product that uses the FASP protocol over UDP.", "wiki": "Aspera"},
    {"name": "BBCP", "aliases": ["bbcp"], "tier": 5, "desc": "BBCP is a point-to-point file copy utility from Stanford that uses multiple TCP streams for speed."},
    {"name": "GridFTP", "aliases": ["grid ftp"], "tier": 5, "desc": "GridFTP is an extension of FTP designed for high-performance, secure data transfer in grid computing."},
    {"name": "MMS", "aliases": ["Microsoft Media Server"], "tier": 5, "desc": "MMS is Microsoft Media Server, a streaming protocol used by Windows Media Services."},
    {"name": "RTSP", "aliases": ["Real Time Streaming Protocol"], "tier": 4, "desc": "RTSP is the Real Time Streaming Protocol for controlling streaming media sessions."},
    {"name": "QUIC", "aliases": ["HTTP/3 transport"], "tier": 4, "desc": "QUIC is a UDP-based transport protocol with built-in encryption, used by HTTP/3."},
]

MESSAGING = [
    {"name": "SchildiChat", "aliases": ["schildi chat"], "tier": 5, "desc": "SchildiChat is a Matrix client for Android and desktop based on Element with extra customization.", "url": "https://schildi.chat"},
    {"name": "Quaternion", "aliases": ["quaternion matrix"], "tier": 5, "desc": "Quaternion is a cross-platform Qt Matrix client.", "url": "https://github.com/quotient-im/Quaternion"},
    {"name": "Spectral", "aliases": ["spectral matrix"], "tier": 5, "desc": "Spectral is a Qt-based Matrix client for desktop.", "url": "https://gitlab.com/spectral-im/spectral"},
    {"name": "Mirage", "aliases": ["mirage matrix"], "tier": 5, "desc": "Mirage is a Matrix client built with Qt Quick.", "url": "https://github.com/mirukana/mirage"},
    {"name": "Polari", "aliases": ["polari irc"], "tier": 4, "desc": "Polari is a simple IRC client for GNOME.", "url": "https://gitlab.gnome.org/GNOME/polari"},
    {"name": "KvIRC", "aliases": ["kvirc client"], "tier": 4, "desc": "KvIRC is a free IRC client with a scriptable interface.", "url": "https://www.kvirc.net"},
    {"name": "Halloy", "aliases": ["halloy irc"], "tier": 5, "desc": "Halloy is an IRC client written in Rust with a modern interface.", "url": "https://github.com/squidowl/halloy"},
]

BELLLABS = [
    {"name": "dc", "aliases": ["desk calculator"], "tier": 4, "desc": "dc is an arbitrary-precision reverse-polish calculator from Unix, traditionally paired with bc.", "url": "https://www.gnu.org/software/bc/"},
    {"name": "Blit", "aliases": ["Blit terminal"], "tier": 6, "desc": "The Blit was a programmable bitmap terminal developed at Bell Labs for Unix.", "wiki": "Blit (computer terminal)"},
    {"name": "System V", "aliases": ["UNIX System V"], "tier": 4, "desc": "System V is a major release of Unix from AT&T Bell Labs, ancestor of many commercial Unixes.", "wiki": "UNIX System V"},
    {"name": "Version 6 Unix", "aliases": ["V6 Unix"], "tier": 5, "desc": "Version 6 Unix was the first widely distributed Unix release from Bell Labs, shipped in 1975.", "wiki": "Version 6 Unix"},
    {"name": "Version 8 Unix", "aliases": ["V8 Unix"], "tier": 6, "desc": "Version 8 Unix was a Bell Labs research release that introduced stream I/O and other Plan 9 precursors.", "wiki": "Version 8 Unix"},
    {"name": "spell", "aliases": ["spell checker"], "tier": 6, "desc": "spell was a Unix spell checker from Bell Labs, later superseded by ispell and aspell."},
    {"name": "units", "aliases": ["units converter"], "tier": 6, "desc": "units is a Unix unit conversion program originally from Bell Labs."},
    {"name": "pic", "aliases": ["pic preprocessor"], "tier": 5, "desc": "pic is a troff preprocessor from Bell Labs for drawing diagrams."},
    {"name": "tbl", "aliases": ["tbl preprocessor"], "tier": 5, "desc": "tbl is a troff preprocessor from Bell Labs for formatting tables."},
    {"name": "refer", "aliases": ["refer preprocessor"], "tier": 6, "desc": "refer is a troff preprocessor from Bell Labs for bibliographic references."},
    {"name": "graph", "aliases": ["graph tool"], "tier": 6, "desc": "graph is a Bell Labs Unix tool for plotting data."},
]

DESKTOP = [
    {"name": "AfterStep", "aliases": ["after step"], "tier": 4, "desc": "AfterStep is a window manager for X11 derived from FVWM, inspired by NeXTSTEP.", "url": "https://www.afterstep.org"},
    {"name": "Blackbox", "aliases": ["blackbox wm"], "tier": 4, "desc": "Blackbox is a minimalist window manager for X11 with a focus on speed and a clean look.", "url": "https://github.com/bbidulock/blackboxwm"},
    {"name": "PekWM", "aliases": ["pekwm wm"], "tier": 5, "desc": "PekWM is a lightweight X11 window manager with window grouping and keybindings.", "url": "https://www.pekwm.org"},
    {"name": "Notion", "aliases": ["notion wm"], "tier": 5, "desc": "Notion is a tiling window manager for X11, a fork of Ion3.", "url": "https://notionwm.net"},
    {"name": "WMFS", "aliases": ["wmfs wm"], "tier": 6, "desc": "WMFS is a lightweight tiling window manager for X11 configured with a simple text file.", "url": "https://github.com/xorg62/wmfs"},
    {"name": "echinus", "aliases": ["echinus wm"], "tier": 6, "desc": "echinus is a lightweight dynamic window manager for X11.", "url": "https://github.com/echinus/echinus"},
    {"name": "ROX Desktop", "aliases": ["ROX"], "tier": 5, "desc": "ROX Desktop is a lightweight desktop environment for Unix-like systems based on the ROX-Filer file manager.", "url": "https://rox.sourceforge.net"},
    {"name": "Étoilé", "aliases": ["Etoile"], "tier": 6, "desc": "Étoilé is a GNUstep-based desktop environment focused on document-centric workflows.", "url": "https://etoileos.org"},
]

ORG = [
    {"name": "Blender Foundation", "aliases": ["Blender"], "tier": 3, "desc": "The Blender Foundation is the Dutch nonprofit that stewards Blender and the Blender Institute.", "url": "https://www.blender.org/foundation/"},
    {"name": "Krita Foundation", "aliases": ["Krita"], "tier": 4, "desc": "The Krita Foundation supports the development of the Krita digital painting application.", "url": "https://krita.org/en/foundation/"},
    {"name": "Haiku Inc.", "aliases": ["Haiku Inc"], "tier": 5, "desc": "Haiku Inc. is the nonprofit that supports the Haiku operating system.", "url": "https://www.haiku-inc.org"},
    {"name": "DragonFly BSD Foundation", "aliases": ["DragonFly Foundation"], "tier": 5, "desc": "The DragonFly BSD Foundation supports the DragonFly BSD operating system.", "url": "https://www.dragonflybsd.org/foundation/"},
    {"name": "Electronic Frontier Foundation", "aliases": ["EFF"], "tier": 3, "desc": "The Electronic Frontier Foundation is a nonprofit defending civil liberties in the digital world.", "url": "https://www.eff.org"},
    {"name": "Wikimedia Foundation", "aliases": ["WMF"], "tier": 2, "desc": "The Wikimedia Foundation operates Wikipedia and other free knowledge projects.", "url": "https://wikimediafoundation.org"},
    {"name": "OpenStreetMap Foundation", "aliases": ["OSMF"], "tier": 4, "desc": "The OpenStreetMap Foundation supports the OpenStreetMap project and its geospatial data.", "url": "https://osmfoundation.org"},
    {"name": "Open Knowledge Foundation", "aliases": ["OKFN"], "tier": 4, "desc": "The Open Knowledge Foundation promotes open knowledge and open data.", "url": "https://okfn.org"},
    {"name": "Open Source Collective", "aliases": ["OSC"], "tier": 5, "desc": "Open Source Collective is a fiscal host for open-source projects on Open Collective.", "url": "https://oscollective.org"},
    {"name": "Open Collective", "aliases": ["OpenCollective"], "tier": 4, "desc": "Open Collective provides transparent funding and fiscal hosting for communities.", "url": "https://opencollective.com"},
    {"name": "Software Heritage", "aliases": ["Software Heritage Foundation"], "tier": 4, "desc": "Software Heritage archives and preserves source code for future generations.", "url": "https://www.softwareheritage.org"},
    {"name": "SPDX", "aliases": ["SPDX standard"], "tier": 4, "desc": "SPDX is an open standard for describing software licenses and supply-chain metadata.", "url": "https://spdx.dev"},
    {"name": "OpenChain", "aliases": ["OpenChain Project"], "tier": 5, "desc": "OpenChain is an ISO standard and project for open-source license compliance.", "url": "https://www.openchainproject.org"},
    {"name": "The Open Group", "aliases": ["Open Group"], "tier": 3, "desc": "The Open Group is a standards consortium that owns the UNIX trademark and publishes POSIX-related standards.", "url": "https://www.opengroup.org"},
    {"name": "IETF", "aliases": ["Internet Engineering Task Force"], "tier": 2, "desc": "The Internet Engineering Task Force develops and promotes voluntary internet standards.", "url": "https://www.ietf.org"},
    {"name": "W3C", "aliases": ["World Wide Web Consortium"], "tier": 1, "desc": "The World Wide Web Consortium develops web standards such as HTML, CSS, and WCAG.", "url": "https://www.w3.org"},
    {"name": "WHATWG", "aliases": ["Web Hypertext Application Technology Working Group"], "tier": 3, "desc": "WHATWG maintains living standards for HTML and related web technologies.", "url": "https://whatwg.org"},
]

EDITOR = [
    {"name": "Kilo", "aliases": ["kilo editor"], "tier": 5, "desc": "Kilo is a small text editor in less than 1,000 lines of C, written as a tutorial by Salvatore Sanfilippo.", "url": "https://github.com/antirez/kilo"},
    {"name": "amp", "aliases": ["amp editor"], "tier": 6, "desc": "amp is a modal text editor written in Rust, inspired by Vim and Kakoune.", "url": "https://github.com/algernon/amp"},
    {"name": "Komodo Edit", "aliases": ["Komodo"], "tier": 4, "desc": "Komodo Edit is a free, multi-language code editor from ActiveState.", "url": "https://www.activestate.com/products/komodo-edit/"},
    {"name": "Notepad", "aliases": ["Windows Notepad"], "tier": 1, "desc": "Notepad is the simple text editor included with Microsoft Windows since 1985.", "wiki": "Windows Notepad"},
    {"name": "jEdit", "aliases": ["jedit editor"], "tier": 3, "desc": "jEdit is a mature, plugin-rich text editor written in Java.", "url": "https://www.jedit.org"},
    {"name": "CudaText", "aliases": ["cuda text"], "tier": 4, "desc": "CudaText is a cross-platform text and code editor written in Free Pascal and Lazarus.", "url": "https://cudatext.github.io"},
    {"name": "RJ TextEd", "aliases": ["RJTextEd"], "tier": 5, "desc": "RJ TextEd is a free Unicode text and source editor for Windows.", "url": "https://www.rj-texted.se"},
    {"name": "EditPad Pro", "aliases": ["EditPad"], "tier": 5, "desc": "EditPad Pro is a commercial text editor for Windows by Just Great Software.", "url": "https://www.editpadpro.com"},
    {"name": "AkelPad", "aliases": ["akel pad"], "tier": 5, "desc": "AkelPad is a small, fast text editor for Windows with plugin support.", "url": "https://akelpad.sourceforge.net"},
    {"name": "Notepad3", "aliases": ["notepad 3"], "tier": 5, "desc": "Notepad3 is a fast, lightweight text editor for Windows based on Scintilla.", "url": "https://www.rizonesoft.com/downloads/notepad3/"},
    {"name": "Notepad4", "aliases": ["notepad 4"], "tier": 6, "desc": "Notepad4 is a fork of Notepad2 with additional features and Unicode support.", "url": "https://github.com/zufuliu/notepad4"},
    {"name": "Metapad", "aliases": ["meta pad"], "tier": 6, "desc": "Metapad is a small, fast Notepad replacement for Windows.", "url": "https://metapad.sourceforge.net"},
    {"name": "Crimson Editor", "aliases": ["crimson"], "tier": 6, "desc": "Crimson Editor is a free text editor for Windows with syntax highlighting.", "url": "http://www.crimsoneditor.com"},
    {"name": "PSPad", "aliases": ["ps pad"], "tier": 5, "desc": "PSPad is a free text editor for Windows aimed at programmers.", "url": "https://www.pspad.com"},
    {"name": "Sakura Editor", "aliases": ["Sakura"], "tier": 6, "desc": "Sakura Editor is a Japanese free text editor for Windows.", "url": "https://sakura-editor.github.io"},
]

FILESYSTEM = [
    {"name": "Reiser4", "aliases": ["reiser 4"], "tier": 5, "desc": "Reiser4 is a journaling filesystem developed by Namesys as the successor to ReiserFS.", "wiki": "Reiser4"},
    {"name": "HAMMER2", "aliases": ["hammer 2"], "tier": 5, "desc": "HAMMER2 is a copy-on-write filesystem developed for DragonFly BSD and the successor to HAMMER.", "wiki": "HAMMER2"},
    {"name": "EROFS", "aliases": ["Enhanced Read-Only File System"], "tier": 4, "desc": "EROFS is a read-only compressed filesystem designed for Android and container images.", "wiki": "EROFS"},
    {"name": "YAFFS", "aliases": ["Yet Another Flash Filing System"], "tier": 5, "desc": "YAFFS is a filesystem designed for NAND flash memory, used in embedded systems.", "wiki": "YAFFS"},
    {"name": "LogFS", "aliases": ["log fs"], "tier": 6, "desc": "LogFS was a flash filesystem for Linux designed to scale to large flash devices; it was removed from the kernel.", "wiki": "LogFS"},
    {"name": "devtmpfs", "aliases": ["dev tmpfs"], "tier": 4, "desc": "devtmpfs is a Linux filesystem that automatically populates /dev with device nodes."},
    {"name": "debugfs", "aliases": ["debug fs"], "tier": 4, "desc": "debugfs is a Linux pseudo-filesystem exposing kernel debugging information."},
    {"name": "configfs", "aliases": ["config fs"], "tier": 5, "desc": "configfs is a Linux pseudo-filesystem for configuring kernel objects from userspace."},
    {"name": "securityfs", "aliases": ["security fs"], "tier": 5, "desc": "securityfs is a Linux pseudo-filesystem used by security modules such as SELinux and AppArmor."},
    {"name": "ramfs", "aliases": ["ram fs"], "tier": 4, "desc": "ramfs is a simple Linux filesystem that stores files in RAM and grows dynamically."},
    {"name": "hugetlbfs", "aliases": ["huge tlb fs"], "tier": 5, "desc": "hugetlbfs is a Linux pseudo-filesystem for mapping huge pages."},
    {"name": "FUSE", "aliases": ["Filesystem in Userspace"], "tier": 3, "desc": "FUSE is a userspace filesystem framework that lets unprivileged programs implement filesystems."},
    {"name": "UFS2", "aliases": ["UFS 2"], "tier": 4, "desc": "UFS2 is the modern version of the Unix File System used by FreeBSD, NetBSD, and OpenBSD."},
]

KERNEL = [
    {"name": "Barrelfish", "aliases": ["barrel fish"], "tier": 5, "desc": "Barrelfish is a research OS from ETH Zurich and Microsoft Research built around a multikernel architecture.", "wiki": "Barrelfish"},
    {"name": "ToaruOS", "aliases": ["Toaru OS"], "tier": 6, "desc": "ToaruOS is a hobby Unix-like operating system with its own kernel and userspace.", "wiki": "ToaruOS"},
    {"name": "Sortix", "aliases": ["sortix os"], "tier": 6, "desc": "Sortix is a small Unix-like operating system and kernel developed by Jonas Termansen.", "wiki": "Sortix"},
    {"name": "Akaros", "aliases": ["akaros os"], "tier": 6, "desc": "Akaros is a research operating system for many-core machines from UC Berkeley.", "wiki": "Akaros"},
    {"name": "Fiasco", "aliases": ["Fiasco microkernel"], "tier": 5, "desc": "Fiasco is a microkernel from TU Dresden and a component of the L4Re system.", "wiki": "Fiasco (microkernel)"},
    {"name": "Pistachio", "aliases": ["L4Ka Pistachio"], "tier": 6, "desc": "Pistachio is an L4 microkernel implementation formerly known as L4Ka::Pistachio.", "wiki": "Pistachio (microkernel)"},
    {"name": "NOVA", "aliases": ["NOVA OS"], "tier": 6, "desc": "NOVA is a microkernel-based OS designed for virtualization, developed at UNSW and NICTA.", "wiki": "NOVA (operating system)"},
    {"name": "Coyotos", "aliases": ["coyotos os"], "tier": 6, "desc": "Coyotos is a secure microkernel research OS descended from EROS.", "wiki": "Coyotos"},
    {"name": "KeyKOS", "aliases": ["KeyKOS os"], "tier": 6, "desc": "KeyKOS was an early capability-based microkernel operating system.", "wiki": "KeyKOS"},
    {"name": "CapROS", "aliases": ["cap ros"], "tier": 6, "desc": "CapROS is an open-source capability-based OS derived from EROS.", "wiki": "CapROS"},
    {"name": "Genode", "aliases": ["genode os"], "tier": 5, "desc": "Genode is an operating-system framework built on a microkernel or hypervisor with a component architecture.", "wiki": "Genode"},
    {"name": "Phantom OS", "aliases": ["phantom"], "tier": 6, "desc": "Phantom OS is a persistent object-oriented operating system.", "wiki": "Phantom OS"},
    {"name": "Collapse OS", "aliases": ["collapse"], "tier": 5, "desc": "Collapse OS is a minimal operating system designed for post-collapse computing on simple hardware.", "wiki": "Collapse OS"},
    {"name": "MenuetOS", "aliases": ["menuet os"], "tier": 5, "desc": "MenuetOS is a compact operating system written entirely in assembly language.", "wiki": "MenuetOS"},
    {"name": "KolibriOS", "aliases": ["kolibri os"], "tier": 5, "desc": "KolibriOS is a tiny, fast operating system written in assembly, forked from MenuetOS.", "wiki": "KolibriOS"},
    {"name": "Syllable", "aliases": ["Syllable Desktop"], "tier": 5, "desc": "Syllable is a lightweight desktop operating system forked from AtheOS.", "wiki": "Syllable Desktop"},
    {"name": "AROS", "aliases": ["AROS Research Operating System"], "tier": 4, "desc": "AROS is an open-source AmigaOS-compatible operating system.", "wiki": "AROS"},
    {"name": "SkyOS", "aliases": ["sky os"], "tier": 6, "desc": "SkyOS was a hobby operating system with a GUI, later released as open source.", "wiki": "SkyOS"},
]

if __name__ == "__main__":
    add_entries("cybercrime", CYBERCRIME)
    add_entries("cpu", CPU)
    add_entries("protocol", PROTOCOL)
    add_entries("messaging", MESSAGING)
    add_entries("belllabs", BELLLABS)
    add_entries("desktop", DESKTOP)
    add_entries("org", ORG)
    add_entries("editor", EDITOR)
    add_entries("filesystem", FILESYSTEM)
    add_entries("kernel", KERNEL)
