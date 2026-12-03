# One in an Exabyte - Tech Surf

A tech/Linux-themed rarity trivia game: a
62-prompt pool, seven random open-ended prompts per surf, 25 seconds each, and
one goal - give the **rarest valid answer** you can think of. Every point carries
you 10 metres further. There is no daily lock and no multiple-choice list; the
whole answer database is in play.

## Run it

```bash
npm install
npm start
# open http://localhost:8080
```

No build step is required. The solo game is plain HTML/CSS/JS and can be served
with any static server, but LAN Party needs the Node server for Socket.IO.
Use `npm start` for both. You can serve the solo game with
`python3 -m http.server 8080`, but not the multiplayer mode.

## The prompts

| Prompt | Answers |
| --- | --- |
| Name a web browser | 173 |
| Name a programming language | 694 |
| Name a Linux distro | 298 |
| Name a kernel | 99 |
| Name a non-Linux-based OS | 467 |
| Name a device manufacturer | 420 |
| Name a web hosting provider | 110 |

The counts are generated from the current dataset (6,442 answers across 62
prompts); the start screen displays the live total. Each surf draws seven
prompts from a shuffled bag, so prompts do not repeat until the bag cycles
through all 62.

### Additional prompt packs

These six prompts came from the latest update to `questions.txt`.

| Prompt | Answers |
| --- | ---: |
| Name a filesystem | 86 |
| Name a bootloader | 54 |
| Name a terminal emulator | 97 |
| Name a Wayland compositor | 47 |
| Name a static site host | 46 |
| Name a Linux shell | 49 |

### Extra prompt packs

The 22 prompts below were added from `questions.txt` and graded as separate
packs. They mix with the core seven in the random surf pool. The core prompts
also received a curated deep-cut pass: early/retro browsers, esoteric languages,
research kernels, Linux-focused hardware makers, and independent hosts.

| Prompt | Answers |
| --- | ---: |
| Name an init service | 42 |
| Name a package manager | 87 |
| Name a text editor | 87 |
| Name a privacy-friendly alternative to a major website | 58 |
| Name a FOSS messaging app | 66 |
| Name a desktop environment or window manager | 80 |
| Name an open-source game | 120 |
| Name a tech news outlet | 85 |
| Name a web server | 65 |
| Name a UI library | 118 |
| Name a Git server or hosting service | 48 |
| Name a social media app | 83 |
| Name a JavaScript framework | 68 |
| Name a JavaScript library | 173 |
| Name a file transfer protocol | 64 |
| Name a CPU architecture | 76 |
| Name something made at Bell Labs | 77 |
| Name an open-source organization | 89 |
| Name a self-hosted media or document app | 100 |
| Name a cybersecurity vulnerability | 118 |
| Name a cybercrime group | 72 |
| Name a network device manufacturer | 81 |

### Questions.txt developer pack

The 21 prompts below came from the latest `questions.txt` pass.

| Prompt | Answers |
| --- | ---: |
| Name a templating engine | 56 |
| Name a database engine | 87 |
| Name a static site generator | 55 |
| Name a CI/CD tool | 62 |
| Name a container runtime or orchestrator | 70 |
| Name an IDE | 84 |
| Name a linter or formatter | 106 |
| Name a build system | 74 |
| Name a cryptography algorithm | 84 |
| Name a VPN or tunnel protocol | 65 |
| Name a message queue or event streaming platform | 76 |
| Name a search engine or search library | 92 |
| Name a DNS resolver, provider or authority | 68 |
| Name a domain registrar | 67 |
| Name a software license | 82 |
| Name a password manager | 63 |
| Name a data structure | 84 |
| Name a game engine | 80 |
| Name a screenshot or screen recording tool | 79 |
| Name a 3D modeling or animation tool | 80 |
| Name a video editor | 70 |
| Name a data cable type (not the connector) | 106 |
| Name an image format | 91 |

### Earlier questions.txt pack

| Prompt | Answers |
| --- | ---: |
| Name a Linux user group | 30 |
| Name an LLM model or family | 51 |
| Name an ISP | 60 |
| Name a gay person in tech | 23 |

## Scoring

| Tier | Name | Points | Depth |
| --- | --- | --- | --- |
| 1 | Byte | 10 | 100 m |
| 2 | Kilobyte | 15 | 150 m |
| 3 | Megabyte | 30 | 300 m |
| 4 | Gigabyte | 60 | 600 m |
| 5 | Terabyte | 85 | 850 m |
| 6 | Exabyte | 100 | 1,000 m |

- 25-second timer per prompt, unlimited guesses within the clock.
- Invalid guesses cost no points; they only cost time.
- Once an answer is accepted the round locks immediately.
- Pass or time out and that prompt scores zero - no deep-cut answer is revealed.
- A perfect surf is 700 points / 7,000 m.
- Rejection messages are deliberately generic and never hint at a valid alternative.
- Best distance, surf count, and accepted-answer count are stored in
  `localStorage`.

Matching normalizes case, punctuation, accents, leading articles, and common
category suffixes. It supports aliases and small typos (Damerau–Levenshtein),
and it rejects common category mistakes with neutral feedback that does not
hint at valid alternatives.

## LAN Party

The live multiplayer mode is at `http://localhost:8080/party.html` (also linked
from the solo start screen). It uses Socket.IO rooms:

- Pick a nickname and create a room, or join with a 4-letter code.
- 2–8 players per room.
- The host can configure max seats and starting lives (1–10, default 3).
- One shared category prompt, one shared hidden fuse (10–30 seconds, with an
  8-second floor when a turn is passed late).
- A valid, unused answer passes the packet to the next active player.
- The table sees the current player's typed answer live, but only while it is
  their turn. Players can type ahead while waiting; the text stays local until
  their turn starts. The accepted answer is announced in the match log.
- Wrong or already-used answers cost no life - only time.
- The holder when the fuse drops loses a life. Last player connected wins.
- No accounts, skins, matchmaking, or rating. Basic hot-potato rules only; the
  extra-heart rarity meter from the full Exabyte mode is not implemented yet.
- The party server loads `data/questions.json` at startup. Restart `npm start`
  after rebuilding the dataset so multiplayer sees the new prompts.

## How rarity is ranked

The dataset is built in four passes:

1. **Candidate extraction** from Wikipedia list pages:
   - [List of web browsers](https://en.wikipedia.org/wiki/List_of_web_browsers)
   - [List of programming languages](https://en.wikipedia.org/wiki/List_of_programming_languages)
   - [List of Linux distributions](https://en.wikipedia.org/wiki/List_of_Linux_distributions)
   - [Comparison of operating system kernels](https://en.wikipedia.org/wiki/Comparison_of_operating_system_kernels)
   - [List of operating systems](https://en.wikipedia.org/wiki/List_of_operating_systems)
   - [List of computer hardware manufacturers](https://en.wikipedia.org/wiki/List_of_computer_hardware_manufacturers)
   - Wikipedia's web-hosting category plus a curated provider list.
2. **Familiarity signal**: 60-day English Wikipedia pageviews per article. The
   percentile within each core prompt becomes a baseline tier. Zero-view /
   missing pages are treated as unranked, not automatically as the rarest
   answer. The 21 extra packs are editorially first: pageviews are used when
   available, but many community frontends and self-hosted apps do not have a
   stable Wikipedia article worth ranking.
3. **Editorial grading**: independent grader agents review every candidate
   against a shared rubric, assign a 1–6 familiarity tier, remove invalid
   category members, add common aliases, and supply category-specific invalid
   answers. Six agents handled the core Wikipedia packs; eight more built and
   graded the 21 extra packs; six more agents built the filesystem, bootloader,
   terminal, Wayland, static-host, and shell packs. The final tier blends the pageview baseline with
   the grader tier, then calibrates the spread within each prompt so roughly 10%
   of answers are 100-point gems and the reflex answers stay at the surface. A
   small "Kilobyte" trap list deliberately penalises famous-as-obscure answers such
   as Arch Linux, Gentoo, Rust, Brave, TempleOS, or Netlify.

4. **Deep-cut pass**: roughly 140 extra answers were researched across the core
   prompts - early/retro browsers, esoteric languages, research kernels,
   Linux-focused hardware makers, independent hosts, and other oddities. These
   are verified against project pages, Wikipedia categories, or official docs.

The result is intentionally a hybrid: pageviews measure broad familiarity,
while the graders catch second-choice/meme dynamics that raw traffic misses.

## Project layout

```
index.html              game shell
css/style.css           surf theme
js/engine.js            normalization, aliases, fuzzy matching, invalid rules
js/app.js               timer, game flow, scoring, results
vendor/pico.min.css     Pico CSS (vendored so the game works offline)
data/questions.json     generated game data (core + extra + new packs)
data/extra_questions.json  generated data for the 21 extra prompts
data/new_questions.json    generated data for the six newest prompts
data/candidates*.json   intermediate candidate data
data/wiki/              cached Wikipedia wikitext
data/cache/             cached Wikipedia API responses
scripts/                extraction / enrichment / grading / build pipeline
grades/                 core grader packets, rubric, and outputs
grades/extra/           extra-prompt packets, spec, and outputs
grades/new/             filesystem/bootloader/terminal/Wayland/static-host/shell packets
party.html              LAN Party multiplayer UI
party-server.mjs        Socket.IO rooms, turns, hidden fuse, lives
js/party.js             LAN Party client
css/party.css           LAN Party styles
server.mjs              static server + Socket.IO
```

## Rebuilding the data

```bash
python3 scripts/parse_lists.py          # wikitext -> candidates
python3 scripts/apply_cache.py          # merge cached pageviews/extracts
python3 scripts/enrich_missing.py       # fetch any missing Wikipedia data
python3 scripts/make_grade_inputs.py    # split into six core grader packets
# run the core graders (see grades/RUBRIC.md), then:
python3 scripts/enrich_extra.py         # pageviews for grades/extra/out-*.json
python3 scripts/build_extra_questions.py
python3 scripts/build_questions.py      # merge core + extras -> data/questions.json
python3 scripts/build_new_questions.py  # filesystem/bootloader/terminal/... packs
python3 scripts/merge_new_questions.py
python3 scripts/sanitize_invalid_messages.py
```

`grades/input-*.json` and `grades/out-*.json` are paired by answer id. If you
regenerate the input packets after changing the candidate lists, re-run the
graders before building; otherwise the old ids will point at the wrong names.

The Wikipedia requests use a descriptive User-Agent and cached responses. The
optional `search.vtluug.org` 4get instance can be used for human-initiated
lookups when a Wikipedia title is missing; results are cached under
`data/search-cache/`.

## Prompt backlog

`questions.txt` in the project root is the source list for the extra prompt
packs. All of its current prompts are now live in the 62-prompt pool; the file is
kept as the human-readable backlog for future additions.

## Notes and limitations

- Wikipedia notability is a filter: extremely obscure distros or hosting
  providers without an article are not in the core dataset. A few curated
  entries may be added by hand.
- Pageviews are a proxy, not a poll of this game's players. The grader layer
  exists to correct for that.
- Some answers are ambiguous or historical. The game keeps the broadest
  reasonable set and rejects only clear category mistakes.
- The extra packs are editorial-first. `scripts/enrich_extra.py` can add
  Wikipedia pageviews later; rerun it, then `build_extra_questions.py` and
  `build_questions.py`. Until then, the UI links sources instead of showing
  pageview counts.
- LAN Party is intentionally basic: room codes, configurable lives, hidden
  fuse, and answer passing. It does not yet include skins, avatars, matchmaking,
  Elo, public room browsing, or the rarity-powered extra-heart meter.
- The UI is intentionally dependency-free apart from the vendored Pico CSS.

Inspired by Pointless and other rarity trivia games. Built as a local, non-commercial
tech/Linux trivia toy.

## Credits

- Wikipedia article text and pageview data are used under Wikipedia's CC BY-SA
  and Wikimedia's API terms; see the individual articles linked in the data.
- [Pico CSS](https://picocss.com) is vendored under `vendor/pico.min.css` (MIT).
- The rarity theme is inspired by Pointless and other rarity trivia games.
