/* LAN Party client. */
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const NAME_KEY = "exabyte-party-name";
  const OLD_NAME_KEY = "krillion-party-name";
  const legacyName = localStorage.getItem(OLD_NAME_KEY);
  if (legacyName && !localStorage.getItem(NAME_KEY)) localStorage.setItem(NAME_KEY, legacyName);
  const screens = ["screen-entry", "screen-room", "screen-game", "screen-over"];
  let state = null;
  let myId = null;
  let lastTurnId = null;
  let lastPromptSeq = null;
  let lastDropCount = 0;
  let typing = null;
  let typingTimer = null;
  let cooldownLeft = 0;
  let topicBannerTimer = null;
  let wasDisconnected = false;

  function show(id) {
    for (const s of screens) $(s).classList.toggle("active", s === id);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  function esc(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }
  function setMessage(el, text, ok) {
    if (!el) return;
    el.textContent = text || "";
    el.className = "party-error" + (ok ? " ok" : "");
  }
  const WS_URL = (location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/ws";
  let ws = null;
  let nextRid = 1;
  const pending = new Map();

  function connect() {
    ws = new WebSocket(WS_URL);
    ws.addEventListener("close", onClose);
    ws.addEventListener("error", onError);
    ws.addEventListener("message", (event) => onMessage(JSON.parse(event.data)));
  }
  function emit(event, payload) {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;
    ws.send(JSON.stringify(Object.assign({ t: event }, payload || {})));
  }
  function emitAck(event, payload, timeout = 5000) {
    return new Promise((resolve) => {
      if (!ws || ws.readyState !== WebSocket.OPEN) {
        resolve({ ok: false, message: "Not connected to the party server." });
        return;
      }
      const rid = nextRid++;
      const timer = setTimeout(() => {
        if (pending.delete(rid)) resolve({ ok: false, message: "The server did not answer. Try again." });
      }, timeout);
      pending.set(rid, (response) => {
        clearTimeout(timer);
        resolve(response);
      });
      ws.send(JSON.stringify(Object.assign({ t: event, rid }, payload || {})));
    });
  }
  function saveName(value) {
    if (value && value.trim().length >= 2) localStorage.setItem(NAME_KEY, value.trim());
  }
  function playerName(id) {
    return state?.players?.find((p) => p.id === id)?.name || "Someone";
  }
  function lifePips(lives) {
    const max = state?.settings?.lives || 3;
    return '<span class="hearts">' + Array.from({ length: max }, (_, i) =>
      '<svg class="life-pip' + (i < lives ? " on" : "") + '" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-4.5-9-9a5 5 0 0 1 9-3 5 5 0 0 1 9 3c-2 4.5-9 9-9 9z"/></svg>'
    ).join("") + "</span>";
  }
  function playerCard(p, compact) {
    const me = p.id === myId;
    const current = state?.phase === "playing" && state.currentId === p.id;
    return '<div class="player-card' + (current ? " current" : "") + (p.eliminated ? " out" : "") + '">' +
      '<span class="avatar">' + esc(p.name.slice(0, 1).toUpperCase()) + "</span>" +
      '<div><div class="pname">' + esc(p.name) + (me ? ' <span class="you">(you)</span>' : "") + "</div>" +
      '<div class="psub">' + (p.isHost ? '<span class="host-badge">Host</span>' : (compact ? "Player" : "Ready")) + "</div></div>" +
      lifePips(p.lives) + "</div>";
  }
  function renderLobby() {
    $("roomCode").textContent = state.code;
    const fuseLabel = state.settings.fuseSeconds ? state.settings.fuseSeconds + "s fuse" : "random fuse";
    $("roomMeta").textContent = state.players.length + " / " + state.settings.maxPlayers + " players · " + state.settings.lives + " lives · " + fuseLabel;
    $("playerCount").textContent = state.players.length + " / " + state.settings.maxPlayers;
    $("roomPlayers").innerHTML = state.players.map((p) => playerCard(p, false)).join("");
    const isHost = state.hostId === myId;
    $("roomMax").value = String(state.settings.maxPlayers);
    $("roomLives").value = String(state.settings.lives);
    $("roomFuse").value = String(state.settings.fuseSeconds || 0);
    $("roomMax").disabled = !isHost;
    $("roomLives").disabled = !isHost;
    $("roomFuse").disabled = !isHost;
    $("startGameBtn").disabled = !isHost || state.players.length < 2;
    $("startGameBtn").textContent = isHost ? (state.players.length < 2 ? "Need 2 players" : "Start game") : "Waiting for host";
    $("lobbyHint").textContent = isHost
      ? (state.players.length < 2 ? "Need 2 players." : "Start when ready.")
      : "Waiting for host.";
    $("hostOnly").style.display = isHost ? "inline-block" : "none";
    show("screen-room");
  }
  function renderGame() {
    if (!state?.prompt) return;
    $("gameCode").textContent = state.code;
    $("roundLabel").textContent = "PROMPT " + state.prompt.seq;
    $("promptText").textContent = state.prompt.text;
    $("promptMeta").textContent = state.prompt.answerCount + " accepted answers · " + state.usedCount + " used this round";
    $("usedCount").textContent = state.usedCount + " / " + state.prompt.answerCount + " answers used";
    $("gamePlayerCount").textContent = state.players.filter((p) => !p.eliminated).length + " alive";
    const ordered = (state.order || []).map((id) => state.players.find((p) => p.id === id)).filter(Boolean);
    $("gamePlayers").innerHTML = (ordered.length ? ordered : state.players).map((p) => playerCard(p, true)).join("");
    const me = state.players.find((p) => p.id === myId);
    const current = state.players.find((p) => p.id === state.currentId);
    const myTurn = state.currentId === myId && me && !me.eliminated;
    const canType = !!me && !me.eliminated;
    const cooling = cooldownLeft > 0;
    $("lanHolder").textContent = myTurn ? "You hold the packet" : (current ? current.name + " holds the packet" : "Waiting…");
    $("lanHolder").className = "lan-holder" + (myTurn ? " yours" : "");
    $("lanHint").textContent = cooling
      ? "New topic. Get ready..."
      : myTurn
        ? "Answer before the hidden fuse runs out."
        : (me?.eliminated ? "You’re out - spectating." : "Watch the packet. You can type ahead while you wait.");
    if (typing && (typing.id !== state.currentId || typing.id === myId)) typing = null;
    $("answerInput").disabled = !canType;
    $("answerBtn").disabled = !myTurn || cooling;
    $("answerInput").placeholder = !canType
      ? "You’re out - spectating"
      : cooling
        ? "New topic - type ahead while you wait..."
        : (myTurn ? "Type a valid answer…" : "Type ahead while you wait…");
    $("answerBtn").textContent = cooling ? "Get ready" : (myTurn ? "Pass it →" : "Waiting");
    if (myTurn && lastTurnId !== myId) {
      setTimeout(() => $("answerInput").focus(), 40);
      const pretyped = $("answerInput").value.trim();
      if (pretyped) setTimeout(() => emit("typing", { text: pretyped.slice(0, 80) }), 40);
    }
    lastTurnId = state.currentId;
    if (lastPromptSeq !== state.prompt.seq) {
      lastPromptSeq = state.prompt.seq;
      $("answerFeedback").textContent = "";
      $("answerFeedback").className = "party-error";
      $("answerInput").value = "";
      typing = null;
      showTopicBanner();
    }
    renderTyping();
    $("partyLog").innerHTML = (state.log || []).map((e) => {
      const tierClass = e.tier ? " tier-" + e.tier : "";
      const tierChip = e.tier ? '<span class="log-tier tier-' + e.tier + '">' + esc(tierLabel(e.tier)) + "</span>" : "";
      return '<div class="log-entry ' + esc(e.kind || "info") + tierClass + '">' + tierChip + esc(e.message) + "</div>";
    }).join("");
    $("partyLog").scrollTop = $("partyLog").scrollHeight;
    const dropCount = (state.log || []).filter((e) => e.kind === "drop").length;
    if (dropCount > lastDropCount) {
      const flash = $("dropFlash");
      flash.classList.remove("show");
      void flash.offsetWidth;
      flash.classList.add("show");
      setTimeout(() => flash.classList.remove("show"), 750);
    }
    lastDropCount = dropCount;
    updateLan();
    show("screen-game");
  }
  function renderOver() {
    const winner = state.players.find((p) => p.id === state.winnerId);
    $("winnerTitle").textContent = winner ? winner.name + " stays connected." : "The packet wins.";
    $("winnerText").textContent = winner
      ? state.log.filter((e) => e.kind === "drop").length + " drops."
      : "";
    const ranked = state.players.slice().sort((a, b) => (a.id === state.winnerId ? -1 : b.id === state.winnerId ? 1 : b.lives - a.lives));
    $("finalStandings").innerHTML = ranked.map((p, i) =>
      '<div class="final-row' + (p.id === state.winnerId ? " winner" : "") + '"><span class="rank">' + (i + 1) + "</span>" +
      '<span class="fname">' + esc(p.name) + (p.id === myId ? " (you)" : "") + "</span>" +
      (p.eliminated ? '<span class="hearts">OUT</span>' : lifePips(p.lives)) + "</div>"
    ).join("");
    const isHost = state.hostId === myId;
    $("rematchBtn").disabled = !isHost;
    $("overHint").textContent = isHost ? "You’re the host - start a rematch when everyone is ready." : "Waiting for the host to start a rematch…";
    show("screen-over");
  }
  function render() {
    if (!state) return;
    document.body.classList.toggle("is-host", state.hostId === myId);
    if (state.phase === "lobby") renderLobby();
    else if (state.phase === "playing") renderGame();
    else renderOver();
  }
  function showTopicBanner() {
    const banner = $("topicBanner");
    if (!banner || !state?.prompt) return;
    $("topicBannerText").textContent = state.prompt.text;
    banner.hidden = false;
    banner.classList.remove("show");
    void banner.offsetWidth;
    banner.classList.add("show");
    clearTimeout(topicBannerTimer);
    topicBannerTimer = setTimeout(() => {
      banner.classList.remove("show");
      banner.hidden = true;
    }, 1300);
  }
  function renderTyping() {
    const el = $("typingPreview");
    if (!el) return;
    if (!state || state.phase !== "playing" || !typing || !typing.text || typing.id === myId || typing.id !== state.currentId) {
      el.textContent = "";
      return;
    }
    el.innerHTML = '<span>' + esc(playerName(typing.id)) + " is typing</span> " +
      '<span class="typing-text">“' + esc(typing.text) + '”</span>';
  }
  function updateLan(tick) {
    const p = $("lanToken");
    const t = tick || null;
    if (!t || !state || state.phase !== "playing") {
      p.style.setProperty("--lan-scale", "1");
      p.setAttribute("class", "lan-token safe");
      return;
    }
    const ratio = Math.max(0, Math.min(1, t.remainingMs / t.totalMs));
    const scale = 1 + (1 - ratio) * 0.4;
    p.style.setProperty("--lan-scale", String(scale));
    p.setAttribute("class", "lan-token" + (ratio < 0.18 ? " danger shake" : ratio < 0.4 ? " shake" : " safe"));
  }
  function resetToEntry(message) {
    state = null;
    lastTurnId = null;
    lastPromptSeq = null;
    show("screen-entry");
    setMessage($("entryError"), message || "", false);
  }

  function initNameFields() {
    const stored = localStorage.getItem(NAME_KEY) || "";
    for (const id of ["createName", "joinName"]) {
      $(id).value = stored;
      $(id).addEventListener("input", () => saveName($(id).value));
    }
  }

  $("createForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = $("createName").value.trim();
    if (name.length < 2) return setMessage($("entryError"), "Pick a name with at least 2 characters.", false);
    saveName(name);
    const res = await emitAck("create", {
      name,
      maxPlayers: Number($("createMax").value),
      lives: Number($("createLives").value),
      fuseSeconds: Number($("createFuse").value),
    });
    if (!res.ok) setMessage($("entryError"), res.message, false);
    else setMessage($("entryError"), "", false);
  });
  $("joinForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = $("joinName").value.trim();
    const code = $("joinCode").value.trim().toUpperCase();
    if (name.length < 2) return setMessage($("entryError"), "Pick a name with at least 2 characters.", false);
    if (code.length !== 4) return setMessage($("entryError"), "Room codes are 4 characters.", false);
    saveName(name);
    const res = await emitAck("join", { name, code });
    if (!res.ok) setMessage($("entryError"), res.message, false);
    else setMessage($("entryError"), "", false);
  });
  $("answerForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!state || state.phase !== "playing") return;
    if (state.currentId !== myId) {
      setMessage($("answerFeedback"), "Wait for your turn. Your answer is saved.", true);
      return;
    }
    if (cooldownLeft > 0) {
      setMessage($("answerFeedback"), "New topic. Wait a moment, then pass it.", true);
      return;
    }
    const input = $("answerInput");
    const text = input.value.trim();
    if (!text) return setMessage($("answerFeedback"), "Type an answer first.", false);
    const res = await emitAck("answer", { text });
    if (!res.ok) {
      setMessage($("answerFeedback"), res.message, false);
      input.select();
      return;
    }
    input.value = "";
    emit("typing", { text: "" });
    typing = null;
    renderTyping();
    const feedback = $("answerFeedback");
    feedback.textContent = "Passed: “" + res.answer + "” - " + tierLabel(res.tier);
    feedback.className = "party-error answer-feedback tier-" + res.tier;
    flashQuality(res.tier);
  });
  $("startGameBtn").addEventListener("click", async () => {
    const res = await emitAck("start", {});
    if (!res.ok) setMessage($("roomError"), res.message, false);
  });
  for (const id of ["roomMax", "roomLives", "roomFuse"]) {
    $(id).addEventListener("change", async () => {
      const res = await emitAck("settings", {
        maxPlayers: Number($("roomMax").value),
        lives: Number($("roomLives").value),
        fuseSeconds: Number($("roomFuse").value),
      });
      if (!res.ok) setMessage($("roomError"), res.message, false);
    });
  }
  $("rematchBtn").addEventListener("click", async () => {
    const res = await emitAck("start", {});
    if (!res.ok) setMessage($("overHint"), res.message, false);
  });
  function leave() {
    emit("leave");
    resetToEntry();
  }
  $("leaveRoomBtn").addEventListener("click", leave);
  $("leaveGameBtn").addEventListener("click", leave);
  $("leaveOverBtn").addEventListener("click", leave);
  $("copyCodeBtn").addEventListener("click", async () => {
    if (!state?.code) return;
    try { await navigator.clipboard.writeText(state.code); } catch (e) { /* optional */ }
    const old = $("copyCodeBtn").textContent;
    $("copyCodeBtn").textContent = "Copied!";
    setTimeout(() => { $("copyCodeBtn").textContent = old; }, 1200);
  });

  $("answerInput").addEventListener("input", () => {
    if (!state || state.phase !== "playing" || state.currentId !== myId) return;
    clearTimeout(typingTimer);
    typingTimer = setTimeout(() => {
      emit("typing", { text: $("answerInput").value.slice(0, 80) });
    }, 80);
  });

  function tierColor(tier) {
    return { 1: "#7ee787", 2: "#ffd166", 3: "#6cb6ff", 4: "#c792ea", 5: "#ff9f6b", 6: "#ffe066" }[tier] || "#55e6d8";
  }
  function flashQuality(tier) {
    const card = document.querySelector(".lan-card");
    if (!card) return;
    card.style.setProperty("--quality-color", tierColor(tier));
    card.classList.remove("quality-flash");
    void card.offsetWidth;
    card.classList.add("quality-flash");
    setTimeout(() => card.classList.remove("quality-flash"), 750);
  }
  function tierLabel(tier) {
    return { 1: "Byte", 2: "Kilobyte", 3: "Megabyte", 4: "Gigabyte", 5: "Terabyte", 6: "Exabyte" }[tier] || "Answer";
  }

  function onMessage(msg) {
    if (msg.t === "hello") {
      myId = msg.id;
      $("connStatus").textContent = "ONLINE";
      if (wasDisconnected && state) resetToEntry("Connection lost. Rejoin with the room code.");
      wasDisconnected = false;
      return;
    }
    if (msg.t === "ack") {
      const resolve = pending.get(msg.rid);
      pending.delete(msg.rid);
      if (resolve) resolve(msg);
      return;
    }
    if (msg.t === "state") {
      state = msg;
      cooldownLeft = msg.cooldownRemainingMs || 0;
      if (state.phase !== "playing") {
        $("topicBanner").hidden = true;
        $("topicBanner").classList.remove("show");
      }
      render();
      return;
    }
    if (msg.t === "typing") {
      typing = msg;
      renderTyping();
      return;
    }
    if (msg.t === "tick" && state?.phase === "playing") {
      const wasCooling = cooldownLeft > 0;
      if (typeof msg.cooldownRemainingMs === "number") cooldownLeft = msg.cooldownRemainingMs;
      updateLan(msg);
      if (state.currentId !== msg.currentId) {
        state.currentId = msg.currentId;
        renderGame();
      } else if (wasCooling !== (cooldownLeft > 0)) {
        renderGame();
      }
    }
  }
  function onClose() {
    for (const resolve of pending.values()) resolve({ ok: false, message: "Connection lost." });
    pending.clear();
    wasDisconnected = true;
    $("connStatus").textContent = "RECONNECTING…";
    setTimeout(connect, 1000);
  }
  function onError() {
    $("connStatus").textContent = "OFFLINE";
    setMessage($("entryError"), "Cannot reach the party server. Is the server running?", false);
  }

  initNameFields();
  const params = new URLSearchParams(location.search);
  if (params.get("code")) $("joinCode").value = params.get("code").toUpperCase().slice(0, 4);
  show("screen-entry");
  connect();
})();
