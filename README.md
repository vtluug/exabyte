# One in an Exabyte - Tech Surf

A tech/Linux rarity trivia game. You get an open-ended prompt ("Name a kernel")
and one goal: give the **rarest valid answer** you can think of. 6,488 graded
answers across 62 prompts, no multiple choice, no daily lock.

Two modes: solo surf (7 prompts, 25 seconds each) and LAN Party (live
multiplayer hot potato at `/party.html`).

## Run it

```bash
cargo run --release      # http://localhost:8080
nix run                  # same, from the flake
```

One Rust binary (axum + tokio) serves the static files and the party websocket.
`PORT` sets the port. `EXABYTE_ROOT` sets the directory to serve from; without
it the server uses the working directory, so run `cargo` from the repo root.

## Deploy it

```bash
nix build .#image
docker load < result
kubectl apply -f k8s.yaml
kubectl port-forward svc/exabyte 8080:80
```

Rooms live in the server's memory, so run **one replica** or pin clients to a
pod with sticky routing.

## Scoring

| Tier | Name | Points | Depth |
| --- | --- | --- | --- |
| 1 | Byte | 10 | 100 m |
| 2 | Kilobyte | 15 | 150 m |
| 3 | Megabyte | 30 | 300 m |
| 4 | Gigabyte | 60 | 600 m |
| 5 | Terabyte | 85 | 850 m |
| 6 | Exabyte | 100 | 1,000 m |

Unlimited guesses inside the 25 seconds; wrong guesses only cost time. The round
locks on the first accepted answer. A pass or a timeout scores zero and reveals
nothing. A perfect surf is 700 points / 7,000 m. Best distance and surf counts
live in `localStorage`.

Matching ignores case, punctuation, accents, leading articles, and category
suffixes ("Dell Inc" to Dell), accepts aliases, and tolerates small typos via
Damerau-Levenshtein. Rejections never hint at a valid answer.

## LAN Party

2-8 players, 4-letter room codes, 1-10 lives (default 3). Everyone shares one
prompt and one hidden fuse (10-30 seconds, 8-second floor when a turn is passed
late). A valid unused answer passes the packet on; whoever holds it when the
fuse drops loses a life. Last player connected wins. The table watches the
current player type, and you can type ahead while you wait.

## Rarity

Candidates come from Wikipedia list pages. Each gets a familiarity baseline from
60-day pageview percentiles within its prompt, then grader agents assign a 1-6
tier against a shared rubric, drop invalid members, and add aliases. The final
tier blends the two and calibrates each prompt so roughly 10% of answers are
100-point gems. A trap list keeps famous-as-obscure answers (Arch Linux, Rust,
Brave, Netlify) cheap. A deep-cut pass added ~140 researched oddities.

## The data

One directory per prompt, one subdirectory per tier, one JSON file per answer:

```
data/meta.json                              tiers, counts, prompt order
data/questions/browser/question.json        prompt text and invalid-answer rules
data/questions/browser/byte/firefox.json    a single answer
data/questions/browser/exabyte/abaco.json
```

The tier is the directory, not a field - move a file to re-grade an answer. The
server walks the tree at startup and serves the assembled
`/data/questions.json` to the browser, so the solo game still does one fetch.

## Rebuilding the data

```bash
python3 scripts/parse_lists.py
python3 scripts/apply_cache.py
python3 scripts/enrich_missing.py
python3 scripts/build_questions.py      # -> data/questions.json
python3 scripts/validate_data.py
python3 scripts/split_questions.py      # questions.json -> data/questions/
```

`data/questions.json` is a pipeline artifact; `data/questions/` is what the
server reads. Restart the server after a rebuild.

## Layout

```
src/main.rs        axum server, static files, websocket upgrade
src/game.rs        data loading, rooms, turns, hidden fuse, lives
src/matching.rs    normalization and fuzzy matching
index.html js/     solo game (engine.js matches answers client-side)
party.html         LAN Party UI and client
data/questions/    the answers, one file each
data/              pipeline artifacts and the Wikipedia caches they came from
scripts/ grades/   build pipeline, grader packets, rubric
flake.nix k8s.yaml package, image, deployment
```
