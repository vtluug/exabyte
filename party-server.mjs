import { readFileSync } from "node:fs";
import { join } from "node:path";

const DATA = JSON.parse(readFileSync(join(process.cwd(), "data", "questions.json"), "utf8"));
const QUESTIONS = DATA.questions;
const MAX_PLAYERS = 8;
const MIN_PLAYERS = 2;
const FUSE_MIN_MS = 10_000;
const FUSE_MAX_MS = 30_000;
const FUSE_FLOOR_MS = 8_000;
const TOPIC_COOLDOWN_MS = 1_000;
const TICK_MS = 200;

/* ---------- answer matching (kept in sync with js/engine.js) ---------- */
const ARTICLES = new Set(["a", "an", "the"]);

function norm(value) {
  let x = String(value || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  x = x
    .replace(/c\+\+/g, " cpp ").replace(/c#/g, " csharp ").replace(/f#/g, " fsharp ")
    .replace(/q#/g, " qsharp ").replace(/j#/g, " jsharp ").replace(/j\+\+/g, " jpp ")
    .replace(/c--/g, " cminusminus ").replace(/c\*/g, " cstar ").replace(/f\*/g, " fstar ")
    .replace(/a\+/g, " aplus ").replace(/&/g, " and ").replace(/['’`]/g, "");
  x = x.replace(/[^a-z0-9]+/g, " ").trim();
  return x.split(/\s+/).filter((w) => w && !ARTICLES.has(w)).join(" ");
}

function compact(s) { return s.replace(/\s+/g, ""); }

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
      if (tail === phrase.join(" ")) { words = words.slice(0, -phrase.length); changed = true; }
      const head = words.slice(0, phrase.length).join(" ");
      if (head === phrase.join(" ")) { words = words.slice(phrase.length); changed = true; }
    }
  }
  return words.join(" ");
}

function damerau(a, b, max) {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  const rows = a.length + 1, cols = b.length + 1;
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
    const n = norm(value);
    if (!n) continue;
    keys.add(n);
    if (n.length >= 4) keys.add(compact(n));
    const stripped = stripNoise(n, questionId);
    if (stripped && stripped !== n && stripped.length >= 2) keys.add(stripped);
    if (questionId === "distro") {
      const noLinux = n.replace(/\bgnu linux\b/g, "").replace(/\blinux\b/g, "").trim();
      if (noLinux && noLinux !== n && noLinux.length >= 2) keys.add(noLinux);
    }
  }
  return keys;
}

function buildLookup(question) {
  const map = new Map();
  for (const answer of question.answers) {
    for (const key of keysFor(answer, question.id)) {
      if (!map.has(key)) map.set(key, answer);
    }
  }
  return { map, questionId: question.id };
}

function findAnswer(lookup, input) {
  const n = norm(input);
  if (!n) return null;
  if (lookup.map.has(n)) return lookup.map.get(n);
  const stripped = stripNoise(n, lookup.questionId);
  if (stripped && lookup.map.has(stripped)) return lookup.map.get(stripped);
  const c = compact(n);
  if (c.length >= 4 && lookup.map.has(c)) return lookup.map.get(c);
  const noVersion = n.replace(/(\s+\d+)+$/, "").trim();
  if (noVersion !== n && noVersion.length >= 3) {
    if (lookup.map.has(noVersion)) return lookup.map.get(noVersion);
    const nv = compact(noVersion);
    if (lookup.map.has(nv)) return lookup.map.get(nv);
  }
  const candidates = [n];
  if (stripped && stripped !== n) candidates.push(stripped);
  let best = null, bestDist = 99;
  for (const candidate of candidates) {
    if (candidate.length < 5) continue;
    const max = candidate.length >= 9 ? 2 : 1;
    for (const [key, answer] of lookup.map) {
      if (key.length < 4 || Math.abs(key.length - candidate.length) > max) continue;
      if (key[0] !== candidate[0] && candidate.length < 8) continue;
      const dist = damerau(candidate, key, max);
      if (dist <= max && dist < bestDist) {
        best = answer; bestDist = dist;
        if (dist === 1) break;
      }
    }
    if (bestDist === 1) break;
  }
  return best;
}

const TRIVIA = QUESTIONS.filter((q) => !q.secret).map((q) => ({ ...q, lookup: buildLookup(q) }));

/* ---------- rooms ---------- */
const rooms = new Map();
const ioRef = { io: null };

function makeCode() {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  for (let attempt = 0; attempt < 100; attempt++) {
    let code = "";
    for (let i = 0; i < 4; i++) code += chars[Math.floor(Math.random() * chars.length)];
    if (!rooms.has(code)) return code;
  }
  return Math.random().toString(36).slice(2, 6).toUpperCase();
}

function clampInt(value, min, max, fallback) {
  const n = Number.parseInt(value, 10);
  return Number.isFinite(n) ? Math.max(min, Math.min(max, n)) : fallback;
}

function cleanName(value) {
  return String(value || "").replace(/[\u0000-\u001f\u007f]/g, "").trim().slice(0, 18);
}

function shuffle(a) {
  const out = a.slice();
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

function addLog(room, message, kind = "info", tier = null) {
  room.log.push({ t: Date.now(), message, kind, tier });
  if (room.log.length > 60) room.log.splice(0, room.log.length - 60);
}

function playerList(room) {
  return [...room.players.values()].map((p) => ({
    id: p.id,
    name: p.name,
    lives: p.lives,
    eliminated: p.eliminated,
    isHost: p.id === room.hostId,
  }));
}

function publicState(room) {
  const q = room.question;
  return {
    code: room.code,
    phase: room.phase,
    hostId: room.hostId,
    settings: room.settings,
    players: playerList(room),
    order: room.order.slice(),
    currentId: room.currentId,
    prompt: q ? { text: q.prompt, short: q.short, answerCount: q.answers.length, seq: room.promptSeq } : null,
    usedCount: room.used.size,
    cooldownRemainingMs: Math.max(0, room.cooldownUntil - Date.now()),
    log: room.log.slice(-24),
    winnerId: room.winnerId,
  };
}

function broadcast(room) {
  if (!ioRef.io) return;
  ioRef.io.to(room.code).emit("party:state", publicState(room));
}

function clearTyping(room) {
  if (!room.typing) return;
  room.typing = null;
  if (ioRef.io) ioRef.io.to(room.code).emit("party:typing", { id: null, text: "" });
}

function emitTick(room) {
  if (!ioRef.io) return;
  ioRef.io.to(room.code).emit("party:tick", {
    remainingMs: Math.max(0, room.fuseEndsAt - Date.now()),
    totalMs: Math.max(1, room.fuseTotalMs),
    cooldownRemainingMs: Math.max(0, room.cooldownUntil - Date.now()),
    currentId: room.currentId,
    phase: room.phase,
  });
}

function activePlayers(room) {
  return room.order.map((id) => room.players.get(id)).filter((p) => p && !p.eliminated);
}

function nextActive(room, fromId) {
  const active = activePlayers(room);
  if (active.length < 2) return active[0] || null;
  const order = room.order;
  const start = Math.max(0, order.indexOf(fromId));
  for (let step = 1; step <= order.length; step++) {
    const p = room.players.get(order[(start + step) % order.length]);
    if (p && !p.eliminated) return p;
  }
  return active[0];
}

function nextPrompt(room, startId) {
  clearTyping(room);
  if (!room.queue.length) room.queue = shuffle([...TRIVIA.keys()]);
  let idx = room.queue.shift();
  if (room.queue.length && idx === room.lastQuestionIdx) {
    room.queue.push(idx);
    idx = room.queue.shift();
  }
  room.lastQuestionIdx = idx;
  room.question = TRIVIA[idx];
  room.used = new Set();
  room.promptSeq += 1;
  room.fuseTotalMs = room.settings.fuseSeconds > 0
    ? room.settings.fuseSeconds * 1000
    : FUSE_MIN_MS + Math.floor(Math.random() * (FUSE_MAX_MS - FUSE_MIN_MS + 1));
  room.cooldownUntil = Date.now() + TOPIC_COOLDOWN_MS;
  room.fuseEndsAt = room.cooldownUntil + room.fuseTotalMs;
  room.currentId = startId;
}

function endGame(room) {
  clearTyping(room);
  const active = activePlayers(room);
  room.phase = "finished";
  room.winnerId = active.length === 1 ? active[0].id : null;
  if (room.winnerId) {
    const winner = room.players.get(room.winnerId);
    addLog(room, `${winner.name} is the last one connected.`, "win");
  } else {
    addLog(room, "The table is empty.", "win");
  }
  broadcast(room);
}

function passTurn(room, fromId) {
  clearTyping(room);
  if (room.used.size >= room.question.answers.length) {
    const next = nextActive(room, fromId);
    if (!next) return endGame(room);
    addLog(room, "The answer pool was exhausted - new prompt.", "prompt");
    nextPrompt(room, next.id);
    broadcast(room);
    return;
  }
  const next = nextActive(room, fromId);
  if (!next || activePlayers(room).length < 2) return endGame(room);
  const remaining = room.fuseEndsAt - Date.now();
  if (remaining < FUSE_FLOOR_MS) {
    room.fuseEndsAt = Date.now() + FUSE_FLOOR_MS;
    room.fuseTotalMs = FUSE_FLOOR_MS;
  }
  room.currentId = next.id;
  broadcast(room);
}

function drop(room) {
  if (room.phase !== "playing") return;
  const p = room.players.get(room.currentId);
  if (!p || p.eliminated) return;
  p.lives -= 1;
  addLog(room, `${p.name} held the packet when it dropped.`, "drop");
  if (p.lives <= 0) {
    p.eliminated = true;
    addLog(room, `${p.name} is out of hearts.`, "out");
  }
  const active = activePlayers(room);
  if (active.length <= 1) {
    endGame(room);
    return;
  }
  const next = nextActive(room, p.id);
  nextPrompt(room, next.id);
  addLog(room, `New prompt: ${room.question.prompt}`, "prompt");
  broadcast(room);
}

function startGame(room) {
  clearTyping(room);
  const players = [...room.players.values()];
  if (players.length < MIN_PLAYERS) return { ok: false, message: "Need at least 2 players." };
  for (const p of players) {
    p.lives = room.settings.lives;
    p.eliminated = false;
  }
  room.phase = "playing";
  room.order = shuffle(players.map((p) => p.id));
  room.winnerId = null;
  room.promptSeq = 0;
  room.lastQuestionIdx = -1;
  room.queue = shuffle([...TRIVIA.keys()]);
  room.used = new Set();
  room.log = [];
  const first = room.order[0];
  nextPrompt(room, first);
  addLog(room, `Game started. ${room.players.get(first).name} holds the packet.`, "start");
  broadcast(room);
  return { ok: true };
}

function leaveRoom(socket, explicit = false) {
  const code = socket.data.roomCode;
  if (!code) return;
  const room = rooms.get(code);
  socket.data.roomCode = null;
  socket.leave(code);
  if (!room) return;
  const p = room.players.get(socket.id);
  if (!p) return;
  const wasCurrent = room.currentId === socket.id;
  const oldIndex = room.order.indexOf(socket.id);
  if (room.typing && room.typing.id === socket.id) clearTyping(room);
  room.players.delete(socket.id);
  room.order = room.order.filter((id) => id !== socket.id);
  if (room.hostId === socket.id) {
    room.hostId = room.players.keys().next().value || null;
    if (room.hostId) addLog(room, `${room.players.get(room.hostId).name} is now the host.`, "info");
  }
  if (room.phase === "playing") {
    if (wasCurrent) {
      let next = null;
      for (let step = 0; step < room.order.length; step++) {
        const candidate = room.players.get(room.order[(oldIndex + step + room.order.length) % room.order.length]);
        if (candidate && !candidate.eliminated) { next = candidate; break; }
      }
      if (next) room.currentId = next.id;
    }
    if (activePlayers(room).length < 2) {
      endGame(room);
    }
  }
  if (room.players.size === 0) {
    rooms.delete(code);
    return;
  }
  addLog(room, `${p.name} left the room.`, "leave");
  broadcast(room);
}

function attachParty(io) {
  ioRef.io = io;

  io.on("connection", (socket) => {
    socket.on("party:create", (payload = {}, ack) => {
      const done = typeof ack === "function" ? ack : () => {};
      if (socket.data.roomCode) return done({ ok: false, message: "You are already in a room." });
      const name = cleanName(payload.name);
      if (name.length < 2) return done({ ok: false, message: "Pick a name with at least 2 characters." });
      const code = makeCode();
      const fuseRaw = clampInt(payload.fuseSeconds, 0, 120, 0);
      const settings = {
        maxPlayers: clampInt(payload.maxPlayers, MIN_PLAYERS, MAX_PLAYERS, MAX_PLAYERS),
        lives: clampInt(payload.lives, 1, 10, 3),
        fuseSeconds: fuseRaw >= 5 ? fuseRaw : 0,
      };
      const room = {
        code,
        hostId: socket.id,
        settings,
        phase: "lobby",
        players: new Map(),
        order: [],
        currentId: null,
        question: null,
        used: new Set(),
        queue: [],
        lastQuestionIdx: -1,
        promptSeq: 0,
        fuseEndsAt: 0,
        fuseTotalMs: 1,
        cooldownUntil: 0,
        log: [],
        winnerId: null,
        typing: null,
      };
      room.players.set(socket.id, { id: socket.id, name, lives: settings.lives, eliminated: false });
      rooms.set(code, room);
      socket.data.roomCode = code;
      socket.join(code);
      addLog(room, `${name} created the room.`, "join");
      broadcast(room);
      done({ ok: true, code });
    });

    socket.on("party:join", (payload = {}, ack) => {
      const done = typeof ack === "function" ? ack : () => {};
      if (socket.data.roomCode) return done({ ok: false, message: "You are already in a room." });
      const code = String(payload.code || "").trim().toUpperCase();
      const room = rooms.get(code);
      if (!room) return done({ ok: false, message: "Room not found." });
      if (room.phase !== "lobby") return done({ ok: false, message: "That game is already in progress." });
      if (room.players.size >= room.settings.maxPlayers) return done({ ok: false, message: "That room is full." });
      const name = cleanName(payload.name);
      if (name.length < 2) return done({ ok: false, message: "Pick a name with at least 2 characters." });
      if ([...room.players.values()].some((p) => p.name.toLowerCase() === name.toLowerCase())) {
        return done({ ok: false, message: "That name is already in the room." });
      }
      room.players.set(socket.id, { id: socket.id, name, lives: room.settings.lives, eliminated: false });
      socket.data.roomCode = code;
      socket.join(code);
      addLog(room, `${name} joined the room.`, "join");
      broadcast(room);
      done({ ok: true, code });
    });

    socket.on("party:settings", (payload = {}, ack) => {
      const done = typeof ack === "function" ? ack : () => {};
      const room = rooms.get(socket.data.roomCode);
      if (!room) return done({ ok: false, message: "Room not found." });
      if (room.hostId !== socket.id) return done({ ok: false, message: "Only the host can change settings." });
      if (room.phase !== "lobby") return done({ ok: false, message: "Settings are locked during a game." });
      room.settings.maxPlayers = Math.max(room.players.size, clampInt(payload.maxPlayers, MIN_PLAYERS, MAX_PLAYERS, room.settings.maxPlayers));
      room.settings.lives = clampInt(payload.lives, 1, 10, room.settings.lives);
      const fuseRaw = clampInt(payload.fuseSeconds, 0, 120, room.settings.fuseSeconds);
      room.settings.fuseSeconds = fuseRaw >= 5 ? fuseRaw : 0;
      broadcast(room);
      done({ ok: true });
    });

    socket.on("party:start", (_, ack) => {
      const done = typeof ack === "function" ? ack : () => {};
      const room = rooms.get(socket.data.roomCode);
      if (!room) return done({ ok: false, message: "Room not found." });
      if (room.hostId !== socket.id) return done({ ok: false, message: "Only the host can start." });
      if (room.phase === "playing") return done({ ok: false, message: "The game is already running." });
      const result = startGame(room);
      done(result);
    });

    socket.on("party:typing", (payload = {}) => {
      const room = rooms.get(socket.data.roomCode);
      if (!room || room.phase !== "playing" || room.currentId !== socket.id) return;
      const text = String(payload.text || "").slice(0, 80);
      room.typing = { id: socket.id, text };
      if (ioRef.io) ioRef.io.to(room.code).emit("party:typing", room.typing);
    });

    socket.on("party:answer", (payload = {}, ack) => {
      const done = typeof ack === "function" ? ack : () => {};
      const room = rooms.get(socket.data.roomCode);
      if (!room) return done({ ok: false, message: "Room not found." });
      if (room.phase !== "playing") return done({ ok: false, message: "The game is not running." });
      if (Date.now() < room.cooldownUntil) return done({ ok: false, message: "New topic just started. Wait a moment." });
      if (room.currentId !== socket.id) return done({ ok: false, message: "It is not your turn." });
      const text = String(payload.text || "").trim().slice(0, 80);
      if (!text) return done({ ok: false, message: "Type an answer first." });
      const answer = findAnswer(room.question.lookup, text);
      if (!answer) return done({ ok: false, message: "Not a valid answer for this prompt." });
      if (room.used.has(answer.id)) return done({ ok: false, message: "That answer has already been used this round." });
      room.used.add(answer.id);
      const p = room.players.get(socket.id);
      addLog(room, `${p.name} passed with “${answer.name}”.`, "answer", answer.tier);
      passTurn(room, socket.id);
      if (room.phase === "playing") broadcast(room);
      done({ ok: true, answer: answer.name, tier: answer.tier });
    });

    socket.on("party:leave", (_, ack) => {
      leaveRoom(socket, true);
      if (typeof ack === "function") ack({ ok: true });
    });

    socket.on("disconnect", () => leaveRoom(socket, false));
  });

  setInterval(() => {
    const now = Date.now();
    for (const room of rooms.values()) {
      if (room.phase !== "playing") continue;
      if (now >= room.fuseEndsAt) drop(room);
      else emitTick(room);
    }
  }, TICK_MS);
}

function tierName(tier) {
  return { 1: "Byte", 2: "Kilobyte", 3: "Megabyte", 4: "Gigabyte", 5: "Terabyte", 6: "Exabyte" }[tier] || "Answer";
}

export { attachParty };
