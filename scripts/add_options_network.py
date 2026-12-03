#!/usr/bin/env python3
"""Add more options to network, desktop, and web prompts."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from add_options_common import add_entries  # noqa: E402

WAYLAND = [
    {"name": "japokwm", "aliases": ["japok wm"], "tier": 6, "desc": "japokwm is a dynamic tiling Wayland compositor based on wlroots and inspired by dwm.", "url": "https://github.com/werererer/japokwm"},
    {"name": "newm", "aliases": ["newm compositor"], "tier": 6, "desc": "newm is a Wayland compositor designed for pen and touch input, built on wlroots.", "url": "https://github.com/jbuchermn/newm"},
    {"name": "wio", "aliases": ["wio compositor"], "tier": 6, "desc": "wio is a Wayland compositor that arranges windows as tiles in a 3D workspace.", "url": "https://github.com/atx/wio"},
    {"name": "kiwmi", "aliases": ["kiwmi compositor"], "tier": 6, "desc": "kiwmi is a programmable Wayland compositor with a Lua configuration API.", "url": "https://github.com/buffet/kiwmi"},
    {"name": "Orbital", "aliases": ["orbital compositor"], "tier": 6, "desc": "Orbital is a Wayland compositor and shell built on wlroots, used by the Orbital desktop.", "url": "https://github.com/giucam/orbital"},
    {"name": "wcwd", "aliases": ["wcwd compositor"], "tier": 6, "desc": "wcwd is a minimal Wayland compositor that displays a single application fullscreen.", "url": "https://github.com/Cloudef/wcwd"},
    {"name": "Jay", "aliases": ["jay compositor"], "tier": 6, "desc": "Jay is a Wayland compositor inspired by dwm and written in Rust.", "url": "https://github.com/mahkoh/jay"},
]

BOOTLOADER = [
    {"name": "LinuxBoot", "aliases": ["linux boot"], "tier": 5, "desc": "LinuxBoot replaces proprietary UEFI DXE drivers with a Linux kernel and initramfs to boot the system.", "url": "https://www.linuxboot.org"},
    {"name": "OpenBIOS", "aliases": ["open bios"], "tier": 5, "desc": "OpenBIOS is a free implementation of IEEE 1275 Open Firmware, used by QEMU and PowerPC emulation.", "url": "https://www.openbios.org"},
    {"name": "SeaBIOS", "aliases": ["sea bios"], "tier": 4, "desc": "SeaBIOS is an open-source 16-bit x86 BIOS implementation used by QEMU and coreboot.", "url": "https://www.seabios.org"},
    {"name": "coreboot", "aliases": ["core boot"], "tier": 3, "desc": "coreboot is a lightweight open-source firmware that initializes hardware and then hands off to a payload or bootloader.", "url": "https://www.coreboot.org"},
    {"name": "OpenSBI", "aliases": ["open sbi"], "tier": 5, "desc": "OpenSBI is the reference RISC-V Supervisor Binary Interface firmware used to boot rich operating systems on RISC-V platforms.", "url": "https://github.com/riscv-software-src/opensbi"},
    {"name": "TianoCore EDK II", "aliases": ["TianoCore", "EDK II", "edk2"], "tier": 4, "desc": "TianoCore EDK II is the open-source reference implementation of UEFI firmware.", "url": "https://www.tianocore.org"},
    {"name": "Depthcharge", "aliases": ["depthcharge payload"], "tier": 6, "desc": "Depthcharge is Chrome OS's coreboot payload that verifies and boots the Chrome OS kernel.", "url": "https://chromium.googlesource.com/chromiumos/platform/depthcharge"},
]

PRIVACY = [
    {"name": "Piped", "aliases": ["piped.video"], "tier": 3, "desc": "Piped is a privacy-friendly YouTube frontend with a lightweight interface and no Google tracking.", "url": "https://piped.video"},
    {"name": "LibreTube", "aliases": ["libretube app"], "tier": 5, "desc": "LibreTube is an Android client for YouTube that uses Piped or local extraction to avoid Google services.", "url": "https://libretube.dev"},
    {"name": "FreeTube", "aliases": ["freetube app"], "tier": 4, "desc": "FreeTube is a desktop YouTube client focused on privacy, with subscriptions and no ads.", "url": "https://freetubeapp.io"},
    {"name": "NewPipe", "aliases": ["newpipe app"], "tier": 4, "desc": "NewPipe is a lightweight Android YouTube and media frontend that does not use Google services.", "url": "https://newpipe.net"},
    {"name": "Teddit", "aliases": ["teddit reddit"], "tier": 5, "desc": "Teddit is a privacy-friendly Reddit frontend that strips tracking and JavaScript.", "url": "https://codeberg.org/teddit/teddit"},
    {"name": "Libreddit", "aliases": ["libreddit reddit"], "tier": 5, "desc": "Libreddit is a privacy-focused Reddit frontend, now continued as Redlib.", "url": "https://github.com/libreddit/libreddit"},
    {"name": "LibreY", "aliases": ["librey search"], "tier": 6, "desc": "LibreY is a privacy-respecting metasearch engine frontend supporting multiple search sources.", "url": "https://github.com/Ahwxorg/LibreY"},
    {"name": "Lingva Translate", "aliases": ["Lingva"], "tier": 5, "desc": "Lingva Translate is a privacy-friendly alternative frontend for Google Translate.", "url": "https://lingva.ml"},
    {"name": "Hyperpipe", "aliases": ["hyperpipe music"], "tier": 6, "desc": "Hyperpipe is a privacy-friendly YouTube Music frontend."},
    {"name": "Beatbump", "aliases": ["beat bump"], "tier": 6, "desc": "Beatbump is an alternative YouTube Music frontend focused on privacy."},
]

GITSERVER = [
    {"name": "GitHub Enterprise Server", "aliases": ["GitHub Enterprise"], "tier": 4, "desc": "GitHub Enterprise Server is the self-hosted edition of GitHub for organizations.", "url": "https://github.com/enterprise"},
    {"name": "GitLab Self-Managed", "aliases": ["GitLab self-hosted"], "tier": 4, "desc": "GitLab Self-Managed is the installable edition of GitLab for hosting Git and CI/CD on your own infrastructure.", "url": "https://about.gitlab.com/install/"},
    {"name": "Bitbucket Data Center", "aliases": ["Bitbucket Server"], "tier": 4, "desc": "Bitbucket Data Center is Atlassian's self-hosted Git server for teams.", "url": "https://www.atlassian.com/software/bitbucket/enterprise"},
    {"name": "Azure DevOps Server", "aliases": ["Azure DevOps Server"], "tier": 4, "desc": "Azure DevOps Server is Microsoft's self-hosted version of Azure DevOps, including Git repositories and pipelines.", "url": "https://azure.microsoft.com/en-us/products/devops/server/"},
]

INIT = [
    {"name": "supervisord", "aliases": ["supervisor"], "tier": 3, "desc": "supervisord is a Python process control system that supervises long-running programs.", "url": "http://supervisord.org"},
    {"name": "Circus", "aliases": ["circus process manager"], "tier": 5, "desc": "Circus is a Python process and socket manager for running and monitoring services.", "url": "https://circus.readthedocs.io"},
    {"name": "s6-linux-init", "aliases": ["s6 linux init"], "tier": 5, "desc": "s6-linux-init is a small init implementation built on the s6 supervision suite.", "url": "https://skarnet.org/software/s6-linux-init/"},
    {"name": "minit", "aliases": ["minit init"], "tier": 6, "desc": "minit is a minimal init system for Linux."},
    {"name": "ninit", "aliases": ["ninit init"], "tier": 6, "desc": "ninit is a small init and service supervisor."},
]

SHELL = [
    {"name": "mrsh", "aliases": ["mrsh shell"], "tier": 5, "desc": "mrsh is a minimal POSIX shell implementation based on the public domain Almquist shell.", "url": "https://github.com/emersion/mrsh"},
    {"name": "gash", "aliases": ["guile ash"], "tier": 6, "desc": "Gash is a POSIX-compatible shell written in Guile Scheme."},
    {"name": "Heirloom sh", "aliases": ["heirloom bourne shell"], "tier": 6, "desc": "Heirloom sh is the Bourne shell from the Heirloom Toolchest, derived from OpenSolaris.", "url": "https://heirloom.sourceforge.net/sh.html"},
]

WEBSERVER = [
    {"name": "OpenResty", "aliases": ["open resty"], "tier": 3, "desc": "OpenResty is a web platform built on nginx and LuaJIT for dynamic request handling.", "url": "https://openresty.org"},
    {"name": "NGINX Unit", "aliases": ["nginx unit"], "tier": 4, "desc": "NGINX Unit is a lightweight polyglot application server that runs applications in multiple languages.", "url": "https://unit.nginx.org"},
    {"name": "Uvicorn", "aliases": ["uvicorn server"], "tier": 4, "desc": "Uvicorn is a fast ASGI server for Python applications, commonly used with FastAPI.", "url": "https://www.uvicorn.org"},
    {"name": "Hypercorn", "aliases": ["hypercorn server"], "tier": 5, "desc": "Hypercorn is an ASGI and WSGI server for Python with HTTP/2 and WebSocket support.", "url": "https://pgjones.gitlab.io/hypercorn/"},
    {"name": "Daphne", "aliases": ["daphne asgi"], "tier": 5, "desc": "Daphne is the original ASGI server for Django Channels and other Python async applications.", "url": "https://github.com/django/daphne"},
    {"name": "Waitress", "aliases": ["waitress wsgi"], "tier": 5, "desc": "Waitress is a production-quality pure-Python WSGI server.", "url": "https://docs.pylonsproject.org/projects/waitress/"},
    {"name": "Undertow", "aliases": ["undertow server"], "tier": 5, "desc": "Undertow is a flexible Java web server from JBoss with blocking and non-blocking handlers.", "url": "https://undertow.io"},
    {"name": "HAProxy", "aliases": ["ha proxy"], "tier": 3, "desc": "HAProxy is a high-performance TCP and HTTP load balancer and reverse proxy.", "url": "https://www.haproxy.org"},
    {"name": "Envoy", "aliases": ["envoy proxy"], "tier": 3, "desc": "Envoy is a high-performance edge and service proxy designed for cloud-native applications.", "url": "https://www.envoyproxy.io"},
    {"name": "Traefik", "aliases": ["traefik proxy"], "tier": 3, "desc": "Traefik is a modern reverse proxy and load balancer with automatic service discovery.", "url": "https://traefik.io"},
    {"name": "Varnish", "aliases": ["varnish cache"], "tier": 4, "desc": "Varnish Cache is an HTTP accelerator that caches responses in front of a web server.", "url": "https://varnish-cache.org"},
    {"name": "Apache Traffic Server", "aliases": ["Traffic Server", "ATS"], "tier": 4, "desc": "Apache Traffic Server is a fast, scalable caching proxy and CDN edge server.", "url": "https://trafficserver.apache.org"},
    {"name": "Squid", "aliases": ["squid proxy"], "tier": 3, "desc": "Squid is a widely used caching proxy server for HTTP, FTP, and other protocols.", "url": "http://www.squid-cache.org"},
]

JSFRAMEWORK = [
    {"name": "SolidStart", "aliases": ["solid start"], "tier": 5, "desc": "SolidStart is the application framework for SolidJS with routing, data loading, and SSR.", "url": "https://start.solidjs.com"},
    {"name": "Fresh", "aliases": ["fresh deno"], "tier": 5, "desc": "Fresh is a Deno web framework that ships no JavaScript to the client by default.", "url": "https://fresh.deno.dev"},
    {"name": "Elysia", "aliases": ["elysiajs"], "tier": 5, "desc": "Elysia is a fast Bun web framework with TypeScript-first routing and validation.", "url": "https://elysiajs.com"},
    {"name": "h3", "aliases": ["h3 framework"], "tier": 5, "desc": "h3 is a minimal HTTP framework for building servers with Web-standard requests and responses.", "url": "https://h3.unjs.io"},
    {"name": "Nitro", "aliases": ["nitro server"], "tier": 5, "desc": "Nitro is a server toolkit that builds and deploys universal web applications.", "url": "https://nitro.build"},
    {"name": "TanStack Start", "aliases": ["tanstack start"], "tier": 5, "desc": "TanStack Start is a full-stack React framework built on TanStack Router and Vinxi.", "url": "https://tanstack.com/start"},
    {"name": "RedwoodJS", "aliases": ["redwood js", "redwoodjs"], "tier": 4, "desc": "RedwoodJS is a full-stack JavaScript framework for building GraphQL-backed web applications.", "url": "https://redwoodjs.com"},
    {"name": "Blitz.js", "aliases": ["blitzjs"], "tier": 5, "desc": "Blitz.js is a full-stack React framework with a zero-API data layer.", "url": "https://blitzjs.com"},
    {"name": "AdonisJS", "aliases": ["adonis js"], "tier": 4, "desc": "AdonisJS is a TypeScript-first Node.js framework with an opinionated MVC structure.", "url": "https://adonisjs.com"},
    {"name": "Feathers", "aliases": ["feathersjs"], "tier": 5, "desc": "Feathers is a lightweight framework for real-time APIs and microservices.", "url": "https://feathersjs.com"},
    {"name": "LoopBack", "aliases": ["loopback.js", "loopbackjs"], "tier": 5, "desc": "LoopBack is a Node.js framework for building APIs from data models and connectors.", "url": "https://loopback.io"},
    {"name": "Waku", "aliases": ["waku react"], "tier": 6, "desc": "Waku is a minimal React framework focused on server components and static rendering.", "url": "https://waku.gg"},
]

if __name__ == "__main__":
    add_entries("wayland", WAYLAND)
    add_entries("bootloader", BOOTLOADER)
    add_entries("privacy", PRIVACY)
    add_entries("gitserver", GITSERVER)
    add_entries("init", INIT)
    add_entries("shell", SHELL)
    add_entries("webserver", WEBSERVER)
    add_entries("jsframework", JSFRAMEWORK)
