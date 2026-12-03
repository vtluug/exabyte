# Editorial grading rubric — One in a Krillion: Tech Dive

You are grading answers for a rarity-trivia game. The audience is tech-curious
people, with a strong Linux/open-source bias. The goal is an **objective
familiarity ranking**, not a list of your personal favourites.

## The six tiers

| Tier | Name | Meaning |
| --- | --- | --- |
| 1 | Plankton | The reflex answer almost everyone in this audience gives first. Extremely famous; dominates the category. |
| 2 | Too Clever | A common "clever" second choice, meme answer, or answer people pick *because* they think it sounds obscure. Use sparingly (roughly 2–8 per category). |
| 3 | Schooler | Familiar and solid. Most tech-curious people know it, but it is one step past the first instinct. |
| 4 | Rare | Genuinely niche. You need to be in the field, or have read the right wiki page, to think of it. |
| 5 | Deep Cut | Obscure, specialist, historical, regional, discontinued, or known mostly inside a subculture. |
| 6 | One in a Krillion | Extremely obscure but still valid. Almost nobody would think of it in 25 seconds. Not necessarily the single most impossible thing in existence. |

`views` is the 60-day English Wikipedia pageview count, supplied as a
calibration signal. High views usually means tier 1–3. Low/zero views usually
means tier 5–6, **but zero can also mean the pageview lookup failed** — use your
own knowledge rather than treating zero as proof of obscurity. Do not simply
copy the supplied baseline `tier`; it is a hint, not an answer.

## Validity rules

- Remove anything that is not actually a member of the prompt's category.
  Examples: a company is not a browser; a version number is not an OS; a
  Linux-based OS is not valid for "non-Linux-based OS"; a web framework is not a
  hosting provider.
- Remove duplicates (same entity under two names). Keep the more recognisable
  name and put the other in aliases.
- Keep a valid item even if it is very obscure. Do not remove something merely
  because you have not heard of it; if the description supports it, keep it.
- If an item is ambiguous (could be valid under one reading), keep it and grade
  it; note the ambiguity in the summary.
- Do not invent new items. If a major valid answer is missing, mention it in the
  summary; the parent process will decide whether to add it.

## Too Clever

Use tier 2 only for answers that are famous *as attempts to look obscure*:
e.g. Arch Linux / Gentoo / Kali for Linux distros, Rust for programming
languages, Brave or Tor Browser for browsers, TempleOS for non-Linux OSes.
These are not rare in practice because the audience reaches for them constantly.
Do not use tier 2 as a general "meme" tier for genuinely obscure things.

## Aliases

Add only common aliases: abbreviations, punctuation/spacing variants, former
names, and the name without a generic suffix. Do not add every possible
misspelling. Examples: `C++` → `cpp`; `Google Chrome` → `chrome`;
`Linux Mint` → `mint`; `Amazon Web Services` → `aws`; `macOS` → `os x`.

## Invalid answers

For each category, provide 3–8 common wrong answers with a short, helpful
rejection message. Matches are exact after normalisation (case, punctuation,
articles, and C++/C# symbols are normalised). Examples:

- distro: `windows` → "Windows is not a Linux distribution."
- language: `html` → "HTML is a markup language, not a programming language."
- kernel: `windows` → "Name the kernel itself, not the operating system."
- non-Linux OS: `ubuntu` → "That is Linux-based, so it does not count here."
- hosting: `wordpress` → "WordPress is software, not a hosting provider."

Do not add an invalid rule for a string that is also a valid answer or alias.

## Output format

Write one JSON file per category. The top-level object must be:

```json
{
  "category": "distro",
  "grades": { "distro-1": 1, "distro-2": 4 },
  "remove": ["distro-99"],
  "aliases": { "distro-1": ["ubuntu linux"] },
  "too_clever": ["distro-3"],
  "invalid": [
    { "match": ["windows"], "message": "Windows is not a Linux distribution." }
  ]
}
```

Rules:

- `grades` must contain a tier 1–6 for **every item you did not remove**.
- Use the exact `id` strings from the input.
- `too_clever` ids should also have grade 2 in `grades`.
- `remove`, `aliases`, `too_clever`, and `invalid` are optional; omit empty ones.
- Keep aliases as arrays of strings.
- Do not modify `data/questions.json`, the input packets, or any other repo file.
- Write your output files under `grades/` with the exact filenames in your task.

## Method

1. Read the task packet and this rubric.
2. Work through the items in order. Use the name, views, description, and your
   knowledge. For large categories, grade in passes: obvious tier 1/2, obvious
   tier 6, then the middle.
3. Check the final distribution. A healthy category has a spread across all six
   tiers, with tier 2 deliberately small. If almost everything is tier 4, you
   are being too conservative; if half the category is tier 6, you are being too
   generous with the abyss.
4. Write the output JSON. Validate it parses with `python3 -m json.tool`.
5. Return a short summary: counts per tier, number removed, and any missing
   major answers or ambiguities.
