# Extra prompt packs — candidate generation + editorial grading

You are helping expand **One in a Krillion: Tech Dive** from 7 prompts to a
28-prompt pool. Each dive randomly picks 7 prompts.

For each assigned category, produce a broad, valid answer set and grade every
answer for familiarity. The audience is tech-curious people with a strong
Linux/open-source bias.

## Tier rubric

| Tier | Name | Meaning |
| --- | --- | --- |
| 1 | Plankton | The reflex answer almost everyone gives first. Extremely famous in this audience. |
| 2 | Too Clever | A common "clever" second choice or meme answer. Use 2–6 per category, not more. |
| 3 | Schooler | Familiar and solid; most tech-curious people know it. |
| 4 | Rare | Genuinely niche; you need to be in the field or have read the right page. |
| 5 | Deep Cut | Obscure, specialist, historical, regional, or subculture-only. |
| 6 | One in a Krillion | Extremely obscure but still valid. Almost nobody would think of it in 25 seconds. |

`wiki` should be the exact English Wikipedia article title when you know it.
Do not guess a wrong title; use `null` if unsure. The parent will fetch
pageviews for valid wiki titles.

`desc` must be a factual, concise description (max 220 characters).

## Breadth requirements

Do not return only the 10 most famous answers. Include mainstream answers,
enthusiast answers, historical/regional answers, and deep cuts. Aim for:

| Category | Minimum answers |
| --- | ---: |
| init | 20 |
| pkg | 35 |
| editor | 40 |
| privacy | 25 |
| messaging | 30 |
| desktop | 45 |
| game | 45 |
| news | 30 |
| webserver | 25 |
| uilibrary | 30 |
| gitserver | 20 |
| social | 35 |
| jsframework | 30 |
| jslibrary | 30 |
| protocol | 25 |
| cpu | 25 |
| belllabs | 30 |
| org | 30 |
| selfhosted | 40 |
| vuln | 30 |
| cybercrime | 25 |

More is welcome if the extra answers are genuinely valid and not padding.

## Category-specific validity

- **init** — init systems / PID 1 service managers (systemd, OpenRC, runit, s6,
  dinit, SysVinit, Upstart, launchd, BusyBox init, procd, finit, shepherd...).
  Not shells, bootloaders, or service scripts.
- **pkg** — package managers (apt, dnf, pacman, apk, zypper, portage, Nix,
  Guix, pip, npm, pnpm, yarn, cargo, gem, composer, brew, flatpak, snap...).
  Not operating systems or generic installers.
- **editor** — text editors (vim, Neovim, Emacs, nano, micro, Helix, Kakoune,
  VS Code, VSCodium, Sublime Text, Kate, gedit, Geany, ed...). Not IDEs or
  word processors unless the line is genuinely blurry; keep the answer valid.
- **privacy** — privacy-respecting frontends/proxies for mainstream services
  (Redlib, Teddit, Nitter, Invidious, Piped, ProxiTok, Wikiless, Whoogle,
  SearXNG, LibreY, 4get, BreezeWiki...). Use the LibRedirect config as a source.
- **messaging** — free/open-source messaging apps/protocols/clients (Signal,
  Element/Matrix, XMPP clients, IRC clients, Briar, Session, Tox, Jami, Wire,
  Rocket.Chat, Mattermost, Zulip, Revolt...). Not social networks or email.
- **desktop** — desktop environments *or* window managers (GNOME, KDE Plasma,
  Xfce, LXQt, MATE, Cinnamon, Budgie, Pantheon, Deepin, i3, sway, Hyprland,
  bspwm, dwm, awesome, Openbox, Fluxbox, IceWM, Weston, COSMIC...). Shells and
  compositors are acceptable if they are commonly used as a desktop/WM.
- **game** — open-source games (SuperTuxKart, 0 A.D., Battle for Wesnoth,
  OpenTTD, Minetest/Luanti, Xonotic, Red Eclipse, Teeworlds, DDraceNetwork,
  Hedgewars, Widelands, OpenRA, Endless Sky, Veloren, Mindustry, Cataclysm: DDA,
  Simon Tatham's Puzzles...). Not proprietary games, even if freeware.
- **news** — tech news outlets/publications (Ars Technica, The Verge, Wired,
  TechCrunch, Engadget, ZDNet, CNET, The Register, Phoronix, Hackaday,
  Tom's Hardware, Slashdot, LWN, DistroWatch, 404 Media, It's FOSS...).
- **webserver** — web server software (Apache HTTP Server, nginx, Caddy,
  Lighttpd, OpenLiteSpeed, IIS, Tomcat, Jetty, Gunicorn, uWSGI, Cherokee,
  Hiawatha, thttpd, Mongoose...). Not reverse proxies unless commonly called a
  web server.
- **uilibrary** — UI/widget toolkits and UI libraries (GTK, Qt, Tk, wxWidgets,
  FLTK, Iced, Slint, egui, Dear ImGui, Flutter, Avalonia, WinUI, SwiftUI,
  Jetpack Compose, LVGL, Nuklear...). Not web CSS frameworks.
- **gitserver** — Git servers / Git hosting services (GitHub, GitLab, Codeberg,
  SourceHut, Gitea, Forgejo, Bitbucket, Gogs, Gerrit, Kallithea, RhodeCode,
  Pagure, Savannah, cgit...). Not version control systems other than Git.
- **social** — social media apps/platforms (Mastodon, Bluesky, Threads, X,
  Instagram, Facebook, TikTok, Reddit, Lemmy, Pixelfed, PeerTube, Diaspora,
  Friendica, Misskey, Pleroma, Discord...). Messaging-only apps are not social
  media; keep the line reasonable.
- **jsframework** — JavaScript frameworks (React, Vue, Angular, Svelte, Solid,
  Qwik, Astro, Next.js, Nuxt, Remix, SvelteKit, Ember, Backbone, Meteor,
  Polymer, Lit, Preact, Alpine...). Not utility libraries.
- **jslibrary** — JavaScript libraries (jQuery, Lodash, Underscore, Axios, D3,
  Chart.js, Three.js, Leaflet, Howler, Moment, Day.js, date-fns, RxJS, GSAP,
  Anime.js, Popper...). Not full frameworks.
- **protocol** — file transfer protocols (FTP, SFTP, SCP, HTTP, HTTPS, WebDAV,
  NFS, SMB/CIFS, AFP, TFTP, FTPS, rsync, BitTorrent, MQTT...). Not
  general-purpose network protocols unless they are used for file transfer.
- **cpu** — CPU instruction set architectures (x86, x86-64, ARM, ARM64, RISC-V,
  MIPS, PowerPC, POWER, SPARC, Itanium, Alpha, PA-RISC, s390x, LoongArch, m68k,
  6502, Z80, AVR, PIC...). Not microarchitectures or specific CPU models unless
  commonly used as an architecture name.
- **belllabs** — things made/invented at Bell Labs (Unix, C, C++, Plan 9,
  Inferno, B, S, AWK, sed, grep, lex, yacc, make, Bourne shell, troff, 9P,
  UTF-8, the transistor, the laser, information theory, the solar cell, the CCD,
  the digital camera, speech synthesis...). Not things merely used there.
- **org** — open-source organizations/foundations (GNU, FSF, KDE, GNOME, Apache
  Software Foundation, Mozilla, Linux Foundation, Software Freedom
  Conservancy, Open Source Initiative, FreeBSD Foundation, Python Software
  Foundation, Rust Foundation, Eclipse Foundation, CNCF, X.Org Foundation,
  VideoLAN...). Not individual projects.
- **selfhosted** — self-hostable content/media apps (Immich, Jellyfin,
  Navidrome, Tandoor, Nextcloud, Seafile, Syncthing, Paperless-ngx,
  PhotoPrism, Home Assistant, Frigate, Sonarr, Radarr, Lidarr, Prowlarr,
  Calibre-Web, Kavita, Komga, Audiobookshelf, Vaultwarden, Miniflux, FreshRSS,
  Wallabag, Linkding, Mealie, Grocy...). Plex is acceptable if you note it is
  not open source; prefer open-source alternatives.
- **vuln** — cybersecurity vulnerability classes (buffer overflow, SQL
  injection, XSS, CSRF, SSRF, XXE, deserialization, privilege escalation,
  use-after-free, double free, integer overflow, race condition, TOCTOU,
  directory traversal, command injection, clickjacking, MITM, DNS spoofing,
  zero-day...). Not specific CVEs or malware names.
- **cybercrime** — cybercrime groups/collectives (RansomHub, ShinyHunters,
  LockBit, BlackCat/ALPHV, Cl0p, REvil, Conti, DarkSide, Lazarus, APT28,
  APT29, Sandworm, FIN7, Scattered Spider, Lapsus$, Anonymous...). Factual
  names only; no operational detail.

## Output schema

One JSON file per category:

```json
{
  "category": "init",
  "prompt": "Name an init service",
  "short": "Init service",
  "answers": [
    {
      "name": "systemd",
      "aliases": ["system d"],
      "tier": 1,
      "desc": "systemd is a suite of basic building blocks for Linux systems, including the init system and service manager.",
      "wiki": "Systemd",
      "url": "https://systemd.io"
    }
  ],
  "invalid": [
    {
      "match": ["bash"],
      "message": "Bash is a shell, not an init service."
    }
  ]
}
```

Rules:

- `answers` must contain at least the minimum count above.
- Every answer needs `name`, `tier`, and `desc`; `aliases`, `wiki`, `url` are optional.
- `tier` is an integer 1–6. Tier 2 should be rare (2–6 per category).
- No duplicate names or alias collisions inside a category.
- `invalid` should have 3–8 common wrong answers with helpful messages.
- Use exact category ids and prompts given in your task.
- Write only your assigned `grades/extra/out-*.json` files. Do not modify
  `data/questions.json` or any other repo file.
- Validate each file with `python3 -m json.tool`.
- Return a short summary: counts per category, tier spread, and any major
  answers you deliberately excluded or were unsure about.

## Method

1. Read this spec.
2. For each assigned category, brainstorm a broad set: mainstream first, then
   enthusiast, historical, regional, and deep-cut answers.
3. Check every answer is actually in the category. Remove padding.
4. Assign tiers from the audience's perspective, not your personal taste.
5. Write the JSON files, validate them, and summarize.
