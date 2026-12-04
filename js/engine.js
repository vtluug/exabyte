/* Answer normalization, fuzzy matching, and rarity lookup. */
(function () {
  "use strict";

  const ARTICLES = new Set(["a", "an", "the"]);

  function norm(value) {
    let x = String(value || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    x = x
      .replace(/c\+\+/g, " cpp ")
      .replace(/c#/g, " csharp ")
      .replace(/f#/g, " fsharp ")
      .replace(/q#/g, " qsharp ")
      .replace(/j#/g, " jsharp ")
      .replace(/j\+\+/g, " jpp ")
      .replace(/c--/g, " cminusminus ")
      .replace(/c\*/g, " cstar ")
      .replace(/f\*/g, " fstar ")
      .replace(/a\+/g, " aplus ")
      .replace(/&/g, " and ")
      .replace(/['’`]/g, "");
    x = x.replace(/[^a-z0-9]+/g, " ").trim();
    const words = x.split(/\s+/).filter(Boolean);
    if (words.length === 1 && words[0] === "a") return "a";
    return words.filter((w) => !ARTICLES.has(w)).join(" ");
  }

  function compact(s) {
    return s.replace(/\s+/g, "");
  }

  function noiseWords(questionId) {
    switch (questionId) {
      case "browser": return ["web browser", "browser"];
      case "language": return ["programming language", "language"];
      case "distro": return ["linux distribution", "distribution", "distro", "linux"];
      case "kernel": return ["operating system kernel", "kernel"];
      case "os": return ["operating system", "os"];
      case "hardware": return ["device manufacturer", "device maker", "devices", "device", "manufacturer", "manufacturers", "corporation", "company", "technologies", "technology", "electronics", "group", "incorporated", "inc", "ltd", "limited", "gmbh", "corp"];
      case "netdevice": return ["network device manufacturer", "network equipment manufacturer", "network hardware manufacturer", "network device", "network equipment", "networking", "network", "manufacturer", "device", "equipment", "systems", "technologies", "technology", "networks", "corporation", "company", "inc", "ltd", "corp"];
      case "hosting": return ["web hosting provider", "web hosting service", "web hosting", "hosting provider", "hosting", "provider", "services", "service", "incorporated", "inc", "llc", "ltd", "company", "cloud"];
      default: return [];
    }
  }

  function stripNoise(s, questionId) {
    let words = s.split(" ").filter(Boolean);
    const noise = noiseWords(questionId).map((w) => w.split(" "));
    let changed = true;
    while (changed) {
      changed = false;
      for (const phrase of noise) {
        if (words.length <= phrase.length) continue;
        const tail = words.slice(-phrase.length).join(" ");
        if (tail === phrase.join(" ")) {
          words = words.slice(0, -phrase.length);
          changed = true;
        }
        const head = words.slice(0, phrase.length).join(" ");
        if (head === phrase.join(" ")) {
          words = words.slice(phrase.length);
          changed = true;
        }
      }
    }
    return words.join(" ");
  }

  function damerau(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    const rows = a.length + 1;
    const cols = b.length + 1;
    const d = Array.from({ length: rows }, () => new Int32Array(cols));
    for (let i = 0; i < rows; i++) d[i][0] = i;
    for (let j = 0; j < cols; j++) d[0][j] = j;
    for (let i = 1; i < rows; i++) {
      let rowMin = Infinity;
      for (let j = 1; j < cols; j++) {
        const cost = a[i - 1] === b[j - 1] ? 0 : 1;
        d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost);
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
          d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
        }
        rowMin = Math.min(rowMin, d[i][j]);
      }
      if (rowMin > max) return max + 1;
    }
    return d[a.length][b.length];
  }

  function keysFor(answer, questionId) {
    const raw = [answer.name].concat(answer.aliases || []);
    const keys = new Set();
    for (const value of raw) {
      let n = norm(value);
      if (!n) continue;
      keys.add(n);
      if (n.length >= 4) keys.add(compact(n));
      const stripped = stripNoise(n, questionId);
      if (stripped && stripped !== n && stripped.length >= 2) {
        keys.add(stripped);
      }
      if (questionId === "distro") {
        const noLinux = n.replace(/\bgnu linux\b/g, "").replace(/\blinux\b/g, "").trim();
        if (noLinux && noLinux !== n && noLinux.length >= 2) {
          keys.add(noLinux);
        }
      }
    }
    return keys;
  }

  function buildLookup(question) {
    const map = new Map();
    const entries = [];
    for (const answer of question.answers) {
      const keys = keysFor(answer, question.id);
      answer._keys = Array.from(keys);
      for (const key of keys) {
        if (!map.has(key)) map.set(key, answer);
      }
      entries.push(answer);
    }
    return { map, entries, questionId: question.id };
  }

  function invalidFor(question, input) {
    const n = norm(input);
    for (const rule of question.invalid || []) {
      for (const match of rule.match || []) {
        const m = norm(match);
        if (n === m) {
          return rule.message || "That does not count for this prompt. Try another answer.";
        }
      }
    }
    return null;
  }

  function findAnswer(lookup, input) {
    const n = norm(input);
    if (!n) return { status: "empty" };
    if (lookup.map.has(n)) return { status: "ok", answer: lookup.map.get(n), via: "exact" };

    const stripped = stripNoise(n, lookup.questionId);
    if (stripped && lookup.map.has(stripped)) {
      return { status: "ok", answer: lookup.map.get(stripped), via: "stripped" };
    }
    const c = compact(n);
    if (c.length >= 4 && lookup.map.has(c)) {
      return { status: "ok", answer: lookup.map.get(c), via: "compact" };
    }
    const noVersion = n.replace(/(\s+\d+)+$/, "").trim();
    if (noVersion !== n && noVersion.length >= 3) {
      if (lookup.map.has(noVersion)) return { status: "ok", answer: lookup.map.get(noVersion), via: "version" };
      const nv = compact(noVersion);
      if (lookup.map.has(nv)) return { status: "ok", answer: lookup.map.get(nv), via: "version" };
    }

    const candidates = [n];
    if (stripped && stripped !== n) candidates.push(stripped);
    let best = null;
    let bestDist = 99;
    for (const candidate of candidates) {
      if (candidate.length < 5) continue;
      const max = candidate.length >= 9 ? 2 : 1;
      for (const [key, answer] of lookup.map) {
        if (key.length < 4 || Math.abs(key.length - candidate.length) > max) continue;
        if (key[0] !== candidate[0] && candidate.length < 8) continue;
        const dist = damerau(candidate, key, max);
        if (dist <= max && dist < bestDist) {
          best = answer;
          bestDist = dist;
          if (dist === 1) break;
        }
      }
      if (bestDist === 1) break;
    }
    if (best) return { status: "ok", answer: best, via: "fuzzy" };
    return { status: "miss" };
  }

  window.ExabyteEngine = { norm, buildLookup, findAnswer, invalidFor, stripNoise };
})();
