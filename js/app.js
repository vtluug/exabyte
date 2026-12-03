/* One in an Exabyte - Tech Surf. */
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const CIRC = 2 * Math.PI * 52;
  const ROUND_SECONDS = 25;
  const STORE = { best: "exabyte-best", surfs: "exabyte-surfs", accepted: "exabyte-accepted", sound: "exabyte-sound", promptBag: "exabyte-prompt-bag", promptLast: "exabyte-prompt-last", promptIds: "exabyte-prompt-ids", pride: "exabyte-pride" };
  const LEGACY = {
    "exabyte-best": "krillion-tech-best",
    "exabyte-surfs": "krillion-tech-dives",
    "exabyte-accepted": "krillion-tech-accepted",
    "exabyte-sound": "krillion-tech-sound",
    "exabyte-prompt-bag": "krillion-tech-prompt-bag",
    "exabyte-prompt-last": "krillion-tech-prompt-last",
    "exabyte-prompt-ids": "krillion-tech-prompt-ids",
    "exabyte-pride": "krillion-tech-pride",
  };
  for (const [nextKey, oldKey] of Object.entries(LEGACY)) {
    if (localStorage.getItem(nextKey) == null) {
      const oldValue = localStorage.getItem(oldKey);
      if (oldValue != null) localStorage.setItem(nextKey, oldValue);
    }
  }

  const state = {
    data: null,
    surf: [],
    index: 0,
    results: [],
    totalPoints: 0,
    totalDepth: 0,
    roundOver: true,
    endAt: 0,
    timerId: null,
    sound: localStorage.getItem(STORE.sound) !== "off",
    audio: null,
    lastQuestion: null,
  };

  const dom = {};
  ["screen-start", "screen-game", "screen-end", "startBtn", "againBtn", "howBtn", "howPanel", "startBest", "startSurfs", "startAnswers", "bestStat", "surfStat", "soundBtn", "progressLabel", "promptText", "answerCount", "timer", "timerRing", "timerNum", "depthFill", "depthLabel", "answerForm", "answerInput", "submitBtn", "hint", "feedback", "reveal", "passBtn", "roundScore", "playcard", "endTitle", "endSubtitle", "endDepth", "endPoints", "endAvg", "endBestTier", "endBreakdown", "shareBtn", "dataMeta"].forEach((id) => { dom[id] = $(id); });

  const TIERS = {
    1: { name: "Byte", color: "#7ee787", points: 10 },
    2: { name: "Kilobyte", color: "#ffd166", points: 15 },
    3: { name: "Megabyte", color: "#6cb6ff", points: 30 },
    4: { name: "Gigabyte", color: "#c792ea", points: 60 },
    5: { name: "Terabyte", color: "#ff9f6b", points: 85 },
    6: { name: "Exabyte", color: "#ffe066", points: 100 },
  };

  function show(screen) {
    for (const s of ["screen-start", "screen-game", "screen-end"]) {
      dom[s].classList.toggle("active", s === screen);
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function fmt(n) {
    return Number(n || 0).toLocaleString("en-US");
  }

  function readInt(key) {
    return Math.max(0, parseInt(localStorage.getItem(key) || "0", 10) || 0);
  }

  function refreshStats() {
    const best = readInt(STORE.best);
    const surfs = readInt(STORE.surfs);
    const accepted = readInt(STORE.accepted);
    dom.startBest.textContent = fmt(best) + " m";
    dom.startSurfs.textContent = fmt(surfs);
    dom.startAnswers.textContent = fmt(accepted);
    dom.bestStat.textContent = "BEST " + fmt(best) + " m";
    dom.surfStat.textContent = "SURF #" + fmt(surfs + 1);
  }

  function beep(freq, duration, type, gain, delay) {
    if (!state.sound) return;
    try {
      state.audio = state.audio || new (window.AudioContext || window.webkitAudioContext)();
      const ctx = state.audio;
      if (ctx.state === "suspended") ctx.resume();
      const osc = ctx.createOscillator();
      const g = ctx.createGain();
      const t0 = ctx.currentTime + (delay || 0);
      osc.type = type || "sine";
      osc.frequency.setValueAtTime(freq, t0);
      g.gain.setValueAtTime(0, t0);
      g.gain.linearRampToValueAtTime(gain || 0.035, t0 + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + duration);
      osc.connect(g).connect(ctx.destination);
      osc.start(t0);
      osc.stop(t0 + duration + 0.02);
    } catch (e) { /* audio is optional */ }
  }

  function sfx(kind) {
    if (kind === "reject") beep(150, 0.14, "sawtooth", 0.025);
    if (kind === "accept") { beep(520, 0.12, "sine", 0.04); beep(780, 0.16, "sine", 0.04, 0.1); }
    if (kind === "tick") beep(880, 0.05, "square", 0.012);
    if (kind === "timeout") { beep(220, 0.18, "triangle", 0.03); beep(140, 0.3, "triangle", 0.03, 0.16); }
  }

  function setTimerDisplay(seconds) {
    const clamped = Math.max(0, seconds);
    dom.timerNum.textContent = String(Math.ceil(clamped));
    dom.timerRing.style.strokeDashoffset = String(CIRC * (1 - clamped / ROUND_SECONDS));
    const label = Math.ceil(clamped) + " seconds remaining";
    if (dom.timer.getAttribute("aria-label") !== label) dom.timer.setAttribute("aria-label", label);
    dom.timer.classList.toggle("warning", clamped <= 10 && clamped > 5);
    dom.timer.classList.toggle("danger", clamped <= 5);
  }

  function stopTimer() {
    if (state.timerId) clearInterval(state.timerId);
    state.timerId = null;
  }

  function tick() {
    const left = (state.endAt - performance.now()) / 1000;
    if (left <= 0) {
      setTimerDisplay(0);
      stopTimer();
      endRound(null, "timeout");
      return;
    }
    setTimerDisplay(left);
    const whole = Math.ceil(left);
    if (whole <= 5 && whole !== state.lastTick) {
      state.lastTick = whole;
      sfx("tick");
    }
  }

  function startTimer() {
    stopTimer();
    state.endAt = performance.now() + ROUND_SECONDS * 1000;
    state.lastTick = null;
    setTimerDisplay(ROUND_SECONDS);
    state.timerId = setInterval(tick, 100);
  }

  function updateDepth(animate) {
    const pct = Math.min(100, (state.totalDepth / 7000) * 100);
    dom.depthFill.style.width = pct + "%";
    dom.depthLabel.textContent = fmt(state.totalDepth) + " m";
    dom.roundScore.textContent = "Surf total: " + fmt(state.totalPoints) + " pts";
  }

  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function readList(key) {
    try {
      const value = JSON.parse(localStorage.getItem(key) || "[]");
      return Array.isArray(value) ? value.filter((item) => typeof item === "string") : [];
    } catch (e) {
      return [];
    }
  }

  function secretUnlocked() {
    return location.hash.toLowerCase().includes("pride") ||
      new URLSearchParams(location.search).has("pride") ||
      localStorage.getItem(STORE.pride) === "on";
  }

  function nextSurfQuestions() {
    const questions = state.data.questions.filter((q) => !q.secret || secretUnlocked());
    const ids = questions.map((q) => q.id);
    const byId = new Map(questions.map((q) => [q.id, q]));
    const valid = new Set(ids);
    let bag = readList(STORE.promptBag).filter((id) => valid.has(id));
    const known = new Set(readList(STORE.promptIds).filter((id) => valid.has(id)));
    const added = ids.filter((id) => !known.has(id) && !bag.includes(id));
    if (added.length) bag = shuffle(added).concat(bag);
    localStorage.setItem(STORE.promptIds, JSON.stringify(ids));
    const last = new Set(readList(STORE.promptLast).filter((id) => valid.has(id)));
    if (bag.length < 7) {
      const queued = new Set(bag);
      const unused = ids.filter((id) => !queued.has(id));
      const fresh = shuffle(unused.filter((id) => !last.has(id)));
      const recent = shuffle(unused.filter((id) => last.has(id)));
      bag = bag.concat(fresh, recent);
    }
    if (bag.length < 7) {
      bag = bag.concat(shuffle(ids.filter((id) => !bag.includes(id))));
    }
    const picked = bag.slice(0, 7);
    localStorage.setItem(STORE.promptBag, JSON.stringify(bag.slice(7)));
    localStorage.setItem(STORE.promptLast, JSON.stringify(picked));
    return picked.map((id) => byId.get(id)).filter(Boolean);
  }

  function startSurf() {
    if (!state.data) return;
    state.surf = nextSurfQuestions();
    state.index = 0;
    state.results = [];
    state.totalPoints = 0;
    state.totalDepth = 0;
    updateDepth();
    refreshStats();
    show("screen-game");
    startRound();
  }

  function startRound() {
    const q = state.surf[state.index];
    state.lastQuestion = q;
    state.roundOver = false;
    state.attempts = 0;
    dom.progressLabel.textContent = "PROMPT " + (state.index + 1) + " / " + state.surf.length;
    dom.promptText.textContent = q.prompt;
    dom.answerCount.textContent = fmt(q.answers.length) + " accepted answers in the database · " + q.short;
    dom.feedback.textContent = "";
    dom.feedback.className = "feedback";
    dom.reveal.hidden = true;
    dom.reveal.innerHTML = "";
    dom.playcard.classList.remove("locked");
    dom.answerInput.value = "";
    dom.answerInput.disabled = false;
    dom.submitBtn.disabled = false;
    dom.passBtn.disabled = false;
    dom.hint.textContent = "Wrong guesses cost time, not points. Keep guessing until the timer runs out.";
    dom.hint.style.display = "";
    dom.roundScore.textContent = "Surf total: " + fmt(state.totalPoints) + " pts";
    setTimerDisplay(ROUND_SECONDS);
    startTimer();
    setTimeout(() => dom.answerInput.focus(), 50);
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function tierBadge(tier) {
    const t = TIERS[tier] || TIERS[1];
    return '<span class="tier-badge" style="--tier:' + t.color + '">' + esc(t.name) + "</span>";
  }

  function revealAccepted(entry) {
    const q = state.lastQuestion;
    const a = entry.answer;
    const t = TIERS[a.tier] || TIERS[1];
    const points = a.points || t.points;
    const depth = points * 10;
    state.totalPoints += points;
    state.totalDepth += depth;
    state.results.push({ q, answer: a, points, depth, input: entry.input, reason: "accepted" });
    updateDepth();
    dom.playcard.classList.add("locked");
    dom.answerInput.disabled = true;
    dom.submitBtn.disabled = true;
    dom.passBtn.disabled = true;
    dom.feedback.textContent = "";
    dom.feedback.className = "feedback";
    dom.reveal.hidden = false;
    dom.reveal.innerHTML =
      '<div class="reveal-head">' + tierBadge(a.tier) +
      "<h3>" + esc(a.name) + "</h3>" +
      '<span class="reveal-points">+' + fmt(points) + " pts · " + fmt(depth) + " m</span></div>" +
      "<p>You named <strong>" + esc(entry.input) + "</strong>. " +
      (entry.via === "fuzzy" ? "We matched it to <strong>" + esc(a.name) + "</strong>." : "Locked in.") +
      (a.tier === 2 ? " That is a famous-as-obscure choice, so it lands in the Kilobyte trap tier." : "") + "</p>" +
      (a.desc ? '<p class="desc">' + esc(a.desc) + "</p>" : "") +
      (a.url ? '<p class="desc"><a href="' + esc(a.url) + '" target="_blank" rel="noopener">source ↗</a></p>'
        : a.wiki ? '<p class="desc"><a href="https://en.wikipedia.org/wiki/' + encodeURIComponent(a.wiki.replace(/ /g, "_")) + '" target="_blank" rel="noopener">article ↗</a></p>' : "") +
      '<div class="next-row"><button type="button" class="next-btn">' +
      (state.index + 1 >= state.surf.length ? "See results" : "Next prompt") + ' <span aria-hidden="true">→</span></button></div>';
    dom.reveal.querySelector(".next-btn").addEventListener("click", nextRound);
    sfx("accept");
    const btn = dom.reveal.querySelector(".next-btn");
    setTimeout(() => btn.focus(), 60);
  }

  function revealMiss(reason) {
    const q = state.lastQuestion;
    const label = reason === "timeout" ? "Time's up" : "Passed";
    const copy = reason === "timeout"
      ? "The 25 seconds ran out before you locked anything in."
      : "You chose to save your time and move on.";
    state.results.push({ q, answer: null, points: 0, depth: 0, input: "", reason: reason });
    dom.playcard.classList.add("locked");
    dom.answerInput.disabled = true;
    dom.submitBtn.disabled = true;
    dom.passBtn.disabled = true;
    dom.feedback.textContent = "";
    dom.feedback.className = "feedback";
    dom.reveal.hidden = false;
    dom.reveal.innerHTML =
      '<div class="reveal-head reveal-bad"><span class="tier-badge" style="--tier:#ff7b6b">0 pts</span>' +
      "<h3>" + esc(label) + "</h3>" +
      '<span class="reveal-points" style="color:#ff7b6b">+0 m</span></div>' +
      "<p>" + esc(copy) + "</p>" +
      '<div class="next-row"><button type="button" class="next-btn">' +
      (state.index + 1 >= state.surf.length ? "See results" : "Next prompt") + ' <span aria-hidden="true">→</span></button></div>';
    dom.reveal.querySelector(".next-btn").addEventListener("click", nextRound);
    if (reason === "timeout") sfx("timeout");
    const btn = dom.reveal.querySelector(".next-btn");
    setTimeout(() => btn.focus(), 60);
  }

  function endRound(answerEntry, reason) {
    if (state.roundOver) return;
    state.roundOver = true;
    stopTimer();
    if (answerEntry) {
      revealAccepted(answerEntry);
    } else {
      revealMiss(reason || "pass");
    }
  }

  function nextRound() {
    if (!state.roundOver) return;
    state.index += 1;
    if (state.index >= state.surf.length) {
      endSurf();
    } else {
      startRound();
    }
  }

  function depthTitle(depth) {
    if (depth >= 7000) return ["One in an exabyte.", "A perfect surf. The deep has nothing left to teach you."];
    if (depth >= 6000) return ["You reached the dark web.", "Specialist knowledge, deep water, no regrets."];
    if (depth >= 4500) return ["The deep web.", "You are well past the reach of sunlight and sensible answers."];
    if (depth >= 3000) return ["The swell.", "A strong surf. You know your way around a man page."];
    if (depth >= 1500) return ["Open water.", "Respectable. There is still a lot of ocean below you."];
    if (depth > 0) return ["Shallow water.", "The packets are laughing. Surf again and go stranger."];
    return ["You wiped out at 0 m.", "Not a single answer locked in. The ocean is patient."];
  }

  function endSurf() {
    const depth = state.totalDepth;
    const [title, subtitle] = depthTitle(depth);
    dom.endTitle.textContent = title;
    dom.endSubtitle.textContent = subtitle;
    dom.endDepth.textContent = fmt(depth);
    dom.endPoints.textContent = fmt(state.totalPoints);
    dom.endAvg.textContent = String(Math.round(state.totalPoints / state.surf.length));
    const withAnswers = state.results.filter((r) => r.answer);
    const best = withAnswers.length ? Math.max(...withAnswers.map((r) => r.answer.tier)) : 0;
    dom.endBestTier.textContent = best ? TIERS[best].name : "-";
    dom.endBreakdown.innerHTML = state.results.map((r, i) => {
      const t = r.answer ? TIERS[r.answer.tier] : null;
      return '<div class="break-row">' +
        '<div><div class="q">' + (i + 1) + " · " + esc(r.q.short) + '</div><div class="a' + (r.answer ? "" : " empty") + '">' +
        (r.answer ? esc(r.answer.name) : (r.reason === "timeout" ? "Timed out" : "Passed")) + "</div></div>" +
        '<div class="t" style="color:' + (t ? t.color : "#ff7b6b") + '">' + (t ? esc(t.name) : "No score") +
        "<small>" + (r.answer ? fmt(r.points) + " pts · " + fmt(r.depth) + " m" : "0 pts · 0 m") + "</small></div></div>";
    }).join("");
    const oldBest = readInt(STORE.best);
    if (depth > oldBest) localStorage.setItem(STORE.best, String(depth));
    localStorage.setItem(STORE.surfs, String(readInt(STORE.surfs) + 1));
    localStorage.setItem(STORE.accepted, String(readInt(STORE.accepted) + withAnswers.length));
    refreshStats();
    show("screen-end");
  }

  function shareText() {
    const lines = ["One in an Exabyte - Tech Surf", fmt(state.totalDepth) + " m · " + fmt(state.totalPoints) + "/700 pts"];
    state.results.forEach((r, i) => {
      if (r.answer) {
        lines.push((i + 1) + ". " + r.q.short + " - " + r.answer.name + " (" + TIERS[r.answer.tier].name + ", " + r.points + " pts)");
      } else {
        lines.push((i + 1) + ". " + r.q.short + " - " + (r.reason === "timeout" ? "timed out" : "passed"));
      }
    });
    return lines.join("\n");
  }

  async function copyResult() {
    const text = shareText();
    try {
      await navigator.clipboard.writeText(text);
    } catch (e) {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
    }
    const old = dom.shareBtn.textContent;
    dom.shareBtn.textContent = "Copied!";
    setTimeout(() => { dom.shareBtn.textContent = old; }, 1600);
  }

  function onSubmit(event) {
    event.preventDefault();
    if (state.roundOver) return;
    const input = dom.answerInput.value.trim();
    if (!input) {
      dom.feedback.textContent = "Type an answer first.";
      dom.feedback.className = "feedback error shake";
      return;
    }
    const q = state.lastQuestion;
    q._lookup = q._lookup || window.ExabyteEngine.buildLookup(q);
    const invalid = window.ExabyteEngine.invalidFor(q, input);
    if (invalid) {
      state.attempts = (state.attempts || 0) + 1;
      dom.feedback.textContent = invalid;
      dom.feedback.className = "feedback error shake";
      sfx("reject");
      dom.answerInput.select();
      return;
    }
    const result = window.ExabyteEngine.findAnswer(q._lookup, input);
    if (result.status === "ok") {
      endRound({ answer: result.answer, input, via: result.via }, "accepted");
      return;
    }
    state.attempts = (state.attempts || 0) + 1;
    const extra = state.attempts >= 3 ? " Try a broader name, a different decade, or check the spelling." : "";
    dom.feedback.textContent = "“" + input + "” is not in this prompt's answer database." + extra;
    dom.feedback.className = "feedback error shake";
    sfx("reject");
    dom.answerInput.select();
  }

  function wire() {
    dom.startBtn.addEventListener("click", startSurf);
    dom.againBtn.addEventListener("click", startSurf);
    dom.howBtn.addEventListener("click", () => {
      dom.howPanel.open = !dom.howPanel.open;
      dom.howBtn.setAttribute("aria-expanded", String(dom.howPanel.open));
    });
    dom.howPanel.addEventListener("toggle", () => {
      dom.howBtn.setAttribute("aria-expanded", String(dom.howPanel.open));
    });
    dom.soundBtn.addEventListener("click", () => {
      state.sound = !state.sound;
      localStorage.setItem(STORE.sound, state.sound ? "on" : "off");
      dom.soundBtn.textContent = state.sound ? "SOUND ON" : "SOUND OFF";
      dom.soundBtn.setAttribute("aria-label", state.sound ? "Mute sound" : "Enable sound");
    });
    dom.answerForm.addEventListener("submit", onSubmit);
    dom.passBtn.addEventListener("click", () => endRound(null, "pass"));
    dom.shareBtn.addEventListener("click", copyResult);
  }

  async function loadData() {
    wire();
    refreshStats();
    dom.soundBtn.textContent = state.sound ? "SOUND ON" : "SOUND OFF";
    dom.startBtn.disabled = true;
    dom.startBtn.textContent = "Loading answers…";
    try {
      const res = await fetch("data/questions.json", { cache: "no-cache" });
      if (!res.ok) throw new Error("HTTP " + res.status);
      state.data = await res.json();
      if (!state.data.questions || state.data.questions.length < 1) throw new Error("no questions");
      const total = state.data.questions.reduce((n, q) => n + q.answers.length, 0);
      dom.dataMeta.textContent = fmt(total) + " answers · " + state.data.questions.length + " prompts · " + (state.data.meta && state.data.meta.generated ? state.data.meta.generated : "local dataset");
      dom.startBtn.disabled = false;
      dom.startBtn.innerHTML = 'Start surfing <span aria-hidden="true">→</span>';
    } catch (err) {
      dom.startBtn.disabled = true;
      dom.startBtn.textContent = "Data not loaded";
      dom.dataMeta.textContent = "data/questions.json missing - is the server running?";
      const p = document.createElement("p");
      p.className = "fineprint";
      p.textContent = "Could not load data/questions.json (" + err.message + "). Start the local server with `npm start` and open http://localhost:8080.";
      dom["screen-start"].querySelector(".hero").appendChild(p);
    }
  }

  loadData();
})();
