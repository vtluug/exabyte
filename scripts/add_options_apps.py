#!/usr/bin/env python3
"""Add more options to package, news, self-hosted, social, and app prompts."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from add_options_common import add_entries  # noqa: E402

PKG = [
    {"name": "Gradle", "aliases": ["gradle build tool"], "tier": 2, "desc": "Gradle is a build automation tool for JVM projects that also manages dependencies.", "url": "https://gradle.org"},
    {"name": "Apache Ant", "aliases": ["Ant"], "tier": 3, "desc": "Apache Ant is a Java build tool that uses XML build files.", "url": "https://ant.apache.org"},
    {"name": "sbt", "aliases": ["Scala Build Tool"], "tier": 3, "desc": "sbt is the Scala build tool and dependency manager.", "url": "https://www.scala-sbt.org"},
    {"name": "Leiningen", "aliases": ["lein"], "tier": 4, "desc": "Leiningen is a build and dependency management tool for Clojure.", "url": "https://leiningen.org"},
    {"name": "Hex", "aliases": ["hex.pm"], "tier": 4, "desc": "Hex is the package manager for the Erlang ecosystem, used by Mix and Rebar3.", "url": "https://hex.pm"},
    {"name": "Mix", "aliases": ["Elixir Mix"], "tier": 3, "desc": "Mix is the build tool and package manager for Elixir projects.", "url": "https://hexdocs.pm/mix/"},
    {"name": "Rebar3", "aliases": ["rebar 3"], "tier": 4, "desc": "Rebar3 is the build tool and package manager for Erlang.", "url": "https://rebar3.org"},
    {"name": "Stack", "aliases": ["Haskell Stack"], "tier": 4, "desc": "Stack is a build tool and package manager for Haskell projects.", "url": "https://docs.haskellstack.org"},
    {"name": "PEAR", "aliases": ["PHP Extension and Application Repository"], "tier": 4, "desc": "PEAR is a PHP package repository and installer for reusable components.", "url": "https://pear.php.net"},
    {"name": "PECL", "aliases": ["PHP Extension Community Library"], "tier": 4, "desc": "PECL is the PHP Extension Community Library, distributing C extensions.", "url": "https://pecl.php.net"},
    {"name": "Ivy", "aliases": ["Apache Ivy"], "tier": 5, "desc": "Apache Ivy is a dependency manager for Java, often used with Ant.", "url": "https://ant.apache.org/ivy/"},
    {"name": "Go modules", "aliases": ["go mod"], "tier": 3, "desc": "Go modules are the dependency management system built into the Go toolchain.", "url": "https://go.dev/ref/mod"},
    {"name": "dep", "aliases": ["Go dep"], "tier": 5, "desc": "dep was an early dependency management tool for Go, now superseded by Go modules.", "url": "https://github.com/golang/dep"},
    {"name": "Glide", "aliases": ["Glide Go"], "tier": 6, "desc": "Glide was a package manager for Go before modules, using glide.yaml.", "url": "https://github.com/Masterminds/glide"},
]

NEWS = [
    {"name": "Bloomberg", "aliases": ["Bloomberg Technology"], "tier": 2, "desc": "Bloomberg is a financial news and data company with extensive technology coverage.", "url": "https://www.bloomberg.com"},
    {"name": "Reuters", "aliases": ["Reuters Technology"], "tier": 2, "desc": "Reuters is an international news agency covering technology, business, and world events.", "url": "https://www.reuters.com"},
    {"name": "The Guardian", "aliases": ["Guardian"], "tier": 2, "desc": "The Guardian is a British news outlet with technology and digital-rights coverage.", "url": "https://www.theguardian.com"},
    {"name": "The Washington Post", "aliases": ["Washington Post"], "tier": 2, "desc": "The Washington Post is an American newspaper with technology and policy reporting.", "url": "https://www.washingtonpost.com"},
    {"name": "The Wall Street Journal", "aliases": ["Wall Street Journal", "WSJ"], "tier": 2, "desc": "The Wall Street Journal is a business newspaper with technology and enterprise coverage.", "url": "https://www.wsj.com"},
    {"name": "Financial Times", "aliases": ["FT"], "tier": 3, "desc": "The Financial Times is a business publication covering technology and markets.", "url": "https://www.ft.com"},
    {"name": "Forbes", "aliases": ["Forbes Technology"], "tier": 2, "desc": "Forbes is a business magazine with technology, startup, and security coverage.", "url": "https://www.forbes.com"},
    {"name": "Business Insider", "aliases": ["Insider"], "tier": 3, "desc": "Business Insider is a business and technology news site.", "url": "https://www.businessinsider.com"},
    {"name": "Mashable", "aliases": [], "tier": 3, "desc": "Mashable is a digital media site covering technology and internet culture.", "url": "https://mashable.com"},
    {"name": "Techdirt", "aliases": ["Tech Dirt"], "tier": 4, "desc": "Techdirt covers technology policy, law, and digital rights.", "url": "https://www.techdirt.com"},
    {"name": "Hacker News", "aliases": ["Y Combinator Hacker News"], "tier": 2, "desc": "Hacker News is Y Combinator's link aggregator focused on technology and startups.", "url": "https://news.ycombinator.com"},
    {"name": "Lobsters", "aliases": ["Lobste.rs"], "tier": 4, "desc": "Lobsters is a computing-focused link aggregator and community.", "url": "https://lobste.rs"},
    {"name": "GeekWire", "aliases": ["Geek Wire"], "tier": 5, "desc": "GeekWire is a technology news site focused on the Pacific Northwest.", "url": "https://www.geekwire.com"},
    {"name": "Recode", "aliases": ["Recode Decode"], "tier": 4, "desc": "Recode was a technology news site founded by Kara Swisher and Walt Mossberg, later folded into Vox."},
    {"name": "Protocol", "aliases": ["Protocol News"], "tier": 5, "desc": "Protocol was a technology news publication owned by Politico, shut down in 2022."},
]

SELFHOSTED = [
    {"name": "Gitea", "aliases": ["Gitea server"], "tier": 2, "desc": "Gitea is a lightweight self-hosted Git service with issues, pull requests, and CI integrations.", "url": "https://about.gitea.com"},
    {"name": "Forgejo", "aliases": ["Forgejo server"], "tier": 3, "desc": "Forgejo is a community fork of Gitea for self-hosted Git collaboration.", "url": "https://forgejo.org"},
    {"name": "Woodpecker CI", "aliases": ["Woodpecker"], "tier": 4, "desc": "Woodpecker is a simple self-hosted CI/CD engine with pipeline-as-code.", "url": "https://woodpecker-ci.org"},
    {"name": "Jenkins", "aliases": ["Jenkins CI"], "tier": 2, "desc": "Jenkins is a self-hosted automation server widely used for CI/CD.", "url": "https://www.jenkins.io"},
    {"name": "Prometheus", "aliases": ["Prometheus monitoring"], "tier": 2, "desc": "Prometheus is an open-source monitoring and alerting toolkit with a time-series database.", "url": "https://prometheus.io"},
    {"name": "Uptime Kuma", "aliases": ["UptimeKuma"], "tier": 3, "desc": "Uptime Kuma is a self-hosted uptime monitoring tool with status pages and notifications.", "url": "https://github.com/louislam/uptime-kuma"},
    {"name": "Proxmox VE", "aliases": ["Proxmox", "Proxmox Virtual Environment"], "tier": 3, "desc": "Proxmox VE is an open-source virtualization platform for VMs and containers.", "url": "https://www.proxmox.com"},
    {"name": "Node-RED", "aliases": ["Node RED"], "tier": 3, "desc": "Node-RED is a flow-based programming tool for wiring together APIs, hardware, and services.", "url": "https://nodered.org"},
    {"name": "n8n", "aliases": ["n8n automation"], "tier": 3, "desc": "n8n is a self-hostable workflow automation platform with a visual editor.", "url": "https://n8n.io"},
    {"name": "NocoDB", "aliases": ["Noco DB"], "tier": 4, "desc": "NocoDB turns databases into spreadsheet-like web interfaces.", "url": "https://nocodb.com"},
    {"name": "Baserow", "aliases": ["Baserow database"], "tier": 4, "desc": "Baserow is an open-source no-code database and Airtable alternative.", "url": "https://baserow.io"},
    {"name": "Directus", "aliases": ["Directus CMS"], "tier": 4, "desc": "Directus is an open-source headless CMS and data platform for SQL databases.", "url": "https://directus.io"},
    {"name": "Strapi", "aliases": ["Strapi CMS"], "tier": 3, "desc": "Strapi is an open-source headless CMS for building APIs.", "url": "https://strapi.io"},
    {"name": "Ghost", "aliases": ["Ghost CMS"], "tier": 2, "desc": "Ghost is an open-source publishing platform for blogs and newsletters.", "url": "https://ghost.org"},
    {"name": "WordPress", "aliases": ["WordPress CMS"], "tier": 1, "desc": "WordPress is an open-source content management system powering a large share of the web.", "url": "https://wordpress.org"},
    {"name": "Drupal", "aliases": ["Drupal CMS"], "tier": 3, "desc": "Drupal is an open-source content management framework for complex sites.", "url": "https://www.drupal.org"},
    {"name": "Joomla", "aliases": ["Joomla CMS"], "tier": 3, "desc": "Joomla is an open-source content management system.", "url": "https://www.joomla.org"},
    {"name": "Hugo", "aliases": ["Hugo static site generator"], "tier": 3, "desc": "Hugo is a fast static site generator written in Go.", "url": "https://gohugo.io"},
    {"name": "Jekyll", "aliases": ["Jekyll static site generator"], "tier": 3, "desc": "Jekyll is a static site generator written in Ruby and integrated with GitHub Pages.", "url": "https://jekyllrb.com"},
    {"name": "MkDocs", "aliases": ["Mk Docs"], "tier": 4, "desc": "MkDocs is a static site generator for project documentation written in Markdown.", "url": "https://www.mkdocs.org"},
    {"name": "Keycloak", "aliases": ["Keycloak IAM"], "tier": 3, "desc": "Keycloak is an open-source identity and access management server.", "url": "https://www.keycloak.org"},
    {"name": "Authentik", "aliases": ["authentik"], "tier": 4, "desc": "Authentik is an open-source identity provider with SSO and policy flows.", "url": "https://goauthentik.io"},
    {"name": "Authelia", "aliases": ["Authelia SSO"], "tier": 4, "desc": "Authelia is an open-source authentication and authorization server for reverse proxies.", "url": "https://www.authelia.com"},
    {"name": "AdGuard Home", "aliases": ["AdGuard DNS"], "tier": 3, "desc": "AdGuard Home is a self-hosted DNS server with ad and tracker blocking.", "url": "https://adguard.com/adguard-home/overview.html"},
    {"name": "Headscale", "aliases": ["Headscale server"], "tier": 4, "desc": "Headscale is an open-source self-hosted control server for Tailscale clients.", "url": "https://headscale.net"},
]

SOCIAL = [
    {"name": "LINE", "aliases": ["Line app"], "tier": 2, "desc": "LINE is a messaging app popular in Japan, Taiwan, and Thailand."},
    {"name": "KakaoTalk", "aliases": ["Kakao Talk"], "tier": 2, "desc": "KakaoTalk is a messaging app dominant in South Korea."},
    {"name": "Viber", "aliases": ["Rakuten Viber"], "tier": 2, "desc": "Viber is a messaging and calling app owned by Rakuten."},
    {"name": "QQ", "aliases": ["Tencent QQ"], "tier": 2, "desc": "QQ is Tencent's long-running messaging and social platform in China."},
    {"name": "Xing", "aliases": ["XING"], "tier": 4, "desc": "Xing is a German professional social network."},
    {"name": "Bebo", "aliases": [], "tier": 4, "desc": "Bebo was an early social networking site popular in the UK and Ireland."},
    {"name": "Hi5", "aliases": ["hi5"], "tier": 4, "desc": "Hi5 was an early social network popular in the 2000s."},
    {"name": "Nextdoor", "aliases": ["Next Door"], "tier": 3, "desc": "Nextdoor is a neighborhood-based social network."},
    {"name": "Ravelry", "aliases": [], "tier": 4, "desc": "Ravelry is a social network for knitters, crocheters, and fiber artists."},
    {"name": "Viadeo", "aliases": [], "tier": 5, "desc": "Viadeo was a French professional social network."},
    {"name": "Tagged", "aliases": [], "tier": 5, "desc": "Tagged was a social discovery network popular in the 2000s."},
]

TERMINAL = [
    {"name": "QTerminal", "aliases": ["Q Terminal"], "tier": 4, "desc": "QTerminal is a lightweight Qt-based terminal emulator used by LXQt.", "url": "https://github.com/lxqt/qterminal"},
    {"name": "KiTTY", "aliases": ["Kitty PuTTY"], "tier": 4, "desc": "KiTTY is a Windows fork of PuTTY with extra session and automation features.", "url": "https://www.9bis.net/kitty/"},
    {"name": "ExtraPuTTY", "aliases": ["Extra PuTTY"], "tier": 5, "desc": "ExtraPuTTY is a PuTTY derivative adding scripting and automation."},
    {"name": "FluentTerminal", "aliases": ["Fluent Terminal"], "tier": 5, "desc": "FluentTerminal is a Windows terminal emulator with Fluent Design and tabs.", "url": "https://github.com/felixse/FluentTerminal"},
    {"name": "Terminus", "aliases": ["Terminus terminal"], "tier": 4, "desc": "Terminus is a modern, extensible terminal emulator for Windows, macOS, and Linux.", "url": "https://termius.com/terminus"},
    {"name": "Electerm", "aliases": ["electerm"], "tier": 4, "desc": "Electerm is an open-source terminal, SSH, and SFTP client built with Electron.", "url": "https://electerm.html5beta.com"},
    {"name": "Termius", "aliases": ["Termius SSH"], "tier": 3, "desc": "Termius is a cross-platform SSH and terminal client with sync and team features.", "url": "https://termius.com"},
    {"name": "mRemoteNG", "aliases": ["mRemote NG"], "tier": 4, "desc": "mRemoteNG is a Windows connection manager for RDP, SSH, VNC, and other protocols.", "url": "https://mremoteng.org"},
    {"name": "Royal TS", "aliases": ["RoyalTS"], "tier": 5, "desc": "Royal TS is a commercial connection management tool for remote systems.", "url": "https://www.royalapps.com/ts/win/features"},
    {"name": "Terminals", "aliases": ["Terminals app"], "tier": 5, "desc": "Terminals is a Windows multi-tab terminal and remote connection client.", "url": "https://github.com/Terminals-Origin/Terminals"},
    {"name": "Sakura", "aliases": ["Sakura terminal"], "tier": 5, "desc": "Sakura is a simple GTK-based terminal emulator.", "url": "https://www.pleyades.net/david/projects/sakura"},
    {"name": "LilyTerm", "aliases": ["Lily Term"], "tier": 6, "desc": "LilyTerm is a lightweight GTK terminal emulator.", "url": "https://github.com/Tetralet/LilyTerm"},
    {"name": "ROXTerm", "aliases": ["ROX Term"], "tier": 6, "desc": "ROXTerm is a GTK terminal emulator designed for the ROX desktop.", "url": "https://roxterm.sourceforge.net"},
    {"name": "Termit", "aliases": ["Termit terminal"], "tier": 6, "desc": "Termit is a small VTE-based terminal emulator.", "url": "https://github.com/nonstop/termit"},
    {"name": "Deepin Terminal", "aliases": ["deepin-terminal"], "tier": 5, "desc": "Deepin Terminal is the terminal emulator of the Deepin desktop environment.", "url": "https://github.com/linuxdeepin/deepin-terminal"},
    {"name": "Pantheon Terminal", "aliases": ["io.elementary.terminal"], "tier": 5, "desc": "Pantheon Terminal is the terminal emulator for elementary OS.", "url": "https://github.com/elementary/terminal"},
]

VULN = [
    {"name": "Blind SQL injection", "aliases": ["blind SQLi"], "tier": 4, "desc": "Blind SQL injection infers database contents from true/false responses or timing delays rather than direct output."},
    {"name": "NoSQL injection", "aliases": ["NoSQLi"], "tier": 4, "desc": "NoSQL injection abuses unsanitized queries in NoSQL databases to bypass filters or extract data."},
    {"name": "Code injection", "aliases": ["code injection attack"], "tier": 3, "desc": "Code injection inserts executable code into an application, often through unsanitized input."},
    {"name": "XML injection", "aliases": ["XMLi"], "tier": 4, "desc": "XML injection manipulates XML documents or queries by injecting markup into input."},
    {"name": "Log injection", "aliases": ["log forging"], "tier": 4, "desc": "Log injection inserts forged entries into application logs, which can mislead analysis or exploit log viewers."},
    {"name": "Email injection", "aliases": ["mail injection"], "tier": 5, "desc": "Email injection abuses mail headers or SMTP commands through unsanitized form input."},
    {"name": "Host header injection", "aliases": ["Host header attack"], "tier": 4, "desc": "Host header injection manipulates the HTTP Host header to poison caches, reset links, or bypass access controls."},
    {"name": "Session hijacking", "aliases": ["session hijack", "cookie hijacking"], "tier": 3, "desc": "Session hijacking steals or guesses a session token to impersonate an authenticated user."},
    {"name": "Cookie tossing", "aliases": ["cookie toss"], "tier": 5, "desc": "Cookie tossing plants a cookie with a broader domain scope to shadow or overwrite another application's cookie."},
    {"name": "HTTP response splitting", "aliases": ["response splitting"], "tier": 4, "desc": "HTTP response splitting uses CRLF injection to add attacker-controlled headers or body content to a response."},
    {"name": "Cross-site tracing", "aliases": ["XST"], "tier": 5, "desc": "Cross-site tracing abused the TRACE method and XST to read headers through cross-site requests."},
    {"name": "Tabnabbing", "aliases": ["tab nabbing", "reverse tabnabbing"], "tier": 4, "desc": "Tabnabbing changes a background tab's page to a phishing login after the user leaves it."},
    {"name": "Formjacking", "aliases": ["form jacking"], "tier": 4, "desc": "Formjacking injects malicious scripts into checkout pages to steal payment card data."},
    {"name": "Magecart", "aliases": ["Magecart group"], "tier": 5, "desc": "Magecart is a loose group of attackers known for card-skimming scripts on e-commerce sites."},
    {"name": "Cryptojacking", "aliases": ["crypto jacking"], "tier": 3, "desc": "Cryptojacking secretly uses a victim's computing resources to mine cryptocurrency."},
    {"name": "Watering hole attack", "aliases": ["watering hole"], "tier": 4, "desc": "A watering hole attack compromises a site frequented by a target group to infect visitors."},
    {"name": "SSI injection", "aliases": ["server-side includes injection"], "tier": 5, "desc": "SSI injection inserts server-side include directives into pages that the server later evaluates."},
    {"name": "Expression Language injection", "aliases": ["EL injection"], "tier": 5, "desc": "Expression Language injection abuses EL evaluation in Java web frameworks to execute code."},
    {"name": "ORM injection", "aliases": ["ORM query injection"], "tier": 5, "desc": "ORM injection abuses unsafe query construction in object-relational mapping layers."},
    {"name": "Blind XSS", "aliases": ["blind cross-site scripting"], "tier": 4, "desc": "Blind XSS stores a payload that executes later in an admin or back-office interface."},
]

UILIBRARY = [
    {"name": "Uno Platform", "aliases": ["Uno"], "tier": 4, "desc": "Uno Platform lets C# and XAML apps run on Windows, Linux, macOS, iOS, Android, and WebAssembly.", "url": "https://platform.uno"},
    {"name": "Blazor", "aliases": ["Blazor WebAssembly"], "tier": 2, "desc": "Blazor is Microsoft's framework for building interactive web UIs with C# and .NET.", "url": "https://dotnet.microsoft.com/apps/aspnet/web-apps/blazor"},
    {"name": "MudBlazor", "aliases": ["Mud Blazor"], "tier": 4, "desc": "MudBlazor is a Material Design component library for Blazor.", "url": "https://mudblazor.com"},
    {"name": "Radzen Blazor", "aliases": ["Radzen"], "tier": 5, "desc": "Radzen Blazor is a set of free Blazor UI components.", "url": "https://blazor.radzen.com"},
    {"name": "Ant Design", "aliases": ["AntD"], "tier": 2, "desc": "Ant Design is a React UI library with enterprise-focused components and design guidelines.", "url": "https://ant.design"},
    {"name": "Material UI", "aliases": ["MUI"], "tier": 2, "desc": "Material UI is a React component library implementing Google's Material Design.", "url": "https://mui.com"},
    {"name": "Chakra UI", "aliases": ["Chakra"], "tier": 3, "desc": "Chakra UI is an accessible React component library with themeable primitives.", "url": "https://chakra-ui.com"},
    {"name": "shadcn/ui", "aliases": ["shadcn"], "tier": 3, "desc": "shadcn/ui is a collection of copy-paste React components built on Radix UI and Tailwind CSS.", "url": "https://ui.shadcn.com"},
    {"name": "Bulma", "aliases": ["Bulma CSS"], "tier": 3, "desc": "Bulma is a modern CSS framework based on Flexbox.", "url": "https://bulma.io"},
    {"name": "Semantic UI", "aliases": ["Semantic"], "tier": 4, "desc": "Semantic UI is a front-end framework with human-readable class names.", "url": "https://semantic-ui.com"},
    {"name": "Mantine", "aliases": ["Mantine UI"], "tier": 3, "desc": "Mantine is a React component library with hooks and theming.", "url": "https://mantine.dev"},
    {"name": "DaisyUI", "aliases": ["Daisy UI"], "tier": 4, "desc": "DaisyUI is a Tailwind CSS component library.", "url": "https://daisyui.com"},
    {"name": "Headless UI", "aliases": ["HeadlessUI"], "tier": 4, "desc": "Headless UI provides unstyled, accessible UI components for React and Vue.", "url": "https://headlessui.com"},
    {"name": "Radix UI", "aliases": ["Radix"], "tier": 4, "desc": "Radix UI provides unstyled, accessible primitives for React.", "url": "https://www.radix-ui.com"},
    {"name": "Base UI", "aliases": ["BaseUI"], "tier": 5, "desc": "Base UI is an unstyled React component library from the creators of Radix, MUI, and Floating UI.", "url": "https://base-ui.com"},
    {"name": "Ark UI", "aliases": ["ArkUI"], "tier": 5, "desc": "Ark UI is a headless UI library for React, Solid, and Vue built on Zag.js.", "url": "https://ark-ui.com"},
    {"name": "Park UI", "aliases": ["ParkUI"], "tier": 6, "desc": "Park UI is a component library built on Ark UI and Panda CSS.", "url": "https://park-ui.com"},
]

GAME = [
    {"name": "ClassiCube", "aliases": ["Classi Cube"], "tier": 4, "desc": "ClassiCube is a lightweight Minecraft-compatible client for many platforms.", "url": "https://www.classicube.net"},
    {"name": "OpenTomb", "aliases": ["Open Tomb"], "tier": 5, "desc": "OpenTomb is an open-source engine for Tomb Raider 1-5.", "url": "https://github.com/opentomb/OpenTomb"},
    {"name": "OpenJK", "aliases": ["Open JK"], "tier": 4, "desc": "OpenJK is an open-source engine for Star Wars Jedi Knight: Jedi Academy and Jedi Outcast.", "url": "https://github.com/JACoders/OpenJK"},
    {"name": "ioquake3", "aliases": ["ioquake 3", "ioq3"], "tier": 4, "desc": "ioquake3 is a cleaned-up, cross-platform Quake III Arena engine.", "url": "https://ioquake3.org"},
    {"name": "dhewm3", "aliases": ["dhewm 3"], "tier": 4, "desc": "dhewm3 is a source port of id Software's Doom 3 engine.", "url": "https://dhewm3.org"},
    {"name": "GZDoom", "aliases": ["GZ Doom"], "tier": 3, "desc": "GZDoom is a feature-rich Doom source port with modern rendering.", "url": "https://zdoom.org"},
    {"name": "PrBoom+", "aliases": ["PrBoom Plus"], "tier": 5, "desc": "PrBoom+ is a Doom source port focused on demo compatibility and speed.", "url": "https://github.com/coelckers/prboom-plus"},
    {"name": "Chocolate Doom", "aliases": ["ChocolateDoom"], "tier": 4, "desc": "Chocolate Doom aims to reproduce the original Doom experience faithfully.", "url": "https://www.chocolate-doom.org"},
    {"name": "Crispy Doom", "aliases": ["CrispyDoom"], "tier": 5, "desc": "Crispy Doom is a limit-removing Doom source port with optional visual enhancements.", "url": "https://github.com/fabiangreffrath/crispy-doom"},
    {"name": "EDuke32", "aliases": ["eDuke32"], "tier": 4, "desc": "EDuke32 is a Duke Nukem 3D source port with modern enhancements.", "url": "https://www.eduke32.com"},
    {"name": "OpenBOR", "aliases": ["Open BOR"], "tier": 5, "desc": "OpenBOR is an open-source beat 'em up game engine.", "url": "https://www.chronocrash.com"},
    {"name": "Ryzom", "aliases": ["Ryzom MMO"], "tier": 4, "desc": "Ryzom is an open-source MMORPG with a science-fantasy setting.", "url": "https://ryzom.com"},
    {"name": "Illarion", "aliases": [], "tier": 5, "desc": "Illarion is a free, open-source MMORPG with a 2D isometric world.", "url": "https://illarion.org"},
    {"name": "Eternal Lands", "aliases": ["EternalLands"], "tier": 5, "desc": "Eternal Lands is a free MMORPG with crafting and skill-based progression.", "url": "https://www.eternal-lands.com"},
    {"name": "Meridian 59", "aliases": ["Meridian59"], "tier": 5, "desc": "Meridian 59 is one of the first 3D MMORPGs; its source was released freely."},
]

HOSTING = [
    {"name": "Fastly", "aliases": ["Fastly CDN"], "tier": 3, "desc": "Fastly is an edge cloud and CDN provider.", "url": "https://www.fastly.com"},
    {"name": "Bunny.net", "aliases": ["Bunny CDN"], "tier": 4, "desc": "Bunny.net is a CDN and edge storage provider.", "url": "https://bunny.net"},
    {"name": "Wasabi", "aliases": ["Wasabi Cloud"], "tier": 4, "desc": "Wasabi is a cloud storage provider focused on affordable hot storage.", "url": "https://wasabi.com"},
    {"name": "A2 Hosting", "aliases": ["A2Hosting"], "tier": 4, "desc": "A2 Hosting is a web host known for shared, VPS, and dedicated plans.", "url": "https://www.a2hosting.com"},
    {"name": "GreenGeeks", "aliases": ["Green Geeks"], "tier": 4, "desc": "GreenGeeks is a web host powered by renewable energy.", "url": "https://www.greengeeks.com"},
    {"name": "InMotion Hosting", "aliases": ["InMotion"], "tier": 4, "desc": "InMotion Hosting offers shared, VPS, and dedicated hosting.", "url": "https://www.inmotionhosting.com"},
    {"name": "Liquid Web", "aliases": ["LiquidWeb"], "tier": 4, "desc": "Liquid Web is a managed hosting provider for businesses.", "url": "https://www.liquidweb.com"},
    {"name": "Kinsta", "aliases": ["Kinsta Hosting"], "tier": 3, "desc": "Kinsta is a managed WordPress hosting provider.", "url": "https://kinsta.com"},
    {"name": "Flywheel", "aliases": ["Flywheel Hosting"], "tier": 4, "desc": "Flywheel is a managed WordPress hosting platform.", "url": "https://getflywheel.com"},
]

if __name__ == "__main__":
    add_entries("pkg", PKG)
    add_entries("news", NEWS)
    add_entries("selfhosted", SELFHOSTED)
    add_entries("social", SOCIAL)
    add_entries("terminal", TERMINAL)
    add_entries("vuln", VULN)
    add_entries("uilibrary", UILIBRARY)
    add_entries("game", GAME)
    add_entries("hosting", HOSTING)
