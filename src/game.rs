use std::collections::{HashMap, HashSet};
use std::sync::OnceLock;
use std::time::{SystemTime, UNIX_EPOCH};

use rand::prelude::*;
use serde::Deserialize;
use serde_json::{json, Value};
use tokio::sync::mpsc::UnboundedSender;

use crate::matching::{build_lookup, find_answer, Lookup};

const MAX_PLAYERS: i64 = 8;
const MIN_PLAYERS: i64 = 2;
const FUSE_MIN_MS: i64 = 10_000;
const FUSE_MAX_MS: i64 = 30_000;
const FUSE_FLOOR_MS: i64 = 8_000;
const TOPIC_COOLDOWN_MS: i64 = 1_000;
const CODE_CHARS: &[u8] = b"ABCDEFGHJKLMNPQRSTUVWXYZ23456789";

#[derive(Deserialize)]
struct RawData {
    questions: Vec<RawQuestion>,
}

#[derive(Deserialize)]
struct RawQuestion {
    id: String,
    prompt: String,
    short: String,
    #[serde(default)]
    secret: bool,
    answers: Vec<Answer>,
}

#[derive(Deserialize)]
pub struct Answer {
    pub id: String,
    pub name: String,
    #[serde(default)]
    pub aliases: Vec<String>,
    pub tier: u8,
}

pub struct Question {
    pub prompt: String,
    pub short: String,
    pub answers: Vec<Answer>,
    pub lookup: Lookup,
}

static TRIVIA: OnceLock<Vec<Question>> = OnceLock::new();
static PAYLOAD: OnceLock<String> = OnceLock::new();

fn read_json(path: &std::path::Path) -> Value {
    let text = std::fs::read_to_string(path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
    serde_json::from_str(&text).unwrap_or_else(|e| panic!("{}: {e}", path.display()))
}

fn answer_number(answer: &Value) -> u64 {
    answer["id"]
        .as_str()
        .and_then(|id| id.rsplit('-').next())
        .and_then(|n| n.parse().ok())
        .unwrap_or(0)
}

fn assemble(dir: &std::path::Path) -> Value {
    let mut meta = read_json(&dir.join("meta.json"));
    let order: Vec<String> = meta["questions"]
        .as_array()
        .expect("meta.questions")
        .iter()
        .map(|id| id.as_str().expect("question id").to_string())
        .collect();
    let tiers = meta["tiers"].clone();
    let mut by_name: HashMap<String, (u8, Value)> = HashMap::new();
    for (number, tier) in tiers.as_object().expect("meta.tiers") {
        let name = tier["name"].as_str().expect("tier name").to_lowercase();
        by_name.insert(
            name,
            (number.parse().expect("tier number"), tier["points"].clone()),
        );
    }

    let mut questions = Vec::new();
    for id in order {
        let qdir = dir.join("questions").join(&id);
        let mut question = read_json(&qdir.join("question.json"));
        let mut answers = Vec::new();
        for (name, (number, points)) in &by_name {
            let tdir = qdir.join(name);
            if !tdir.is_dir() {
                continue;
            }
            for entry in std::fs::read_dir(&tdir).expect("tier dir") {
                let path = entry.expect("tier entry").path();
                if path.extension().and_then(|e| e.to_str()) != Some("json") {
                    continue;
                }
                let mut answer = read_json(&path);
                answer["tier"] = json!(number);
                answer["points"] = points.clone();
                answers.push(answer);
            }
        }
        answers.sort_by_key(answer_number);
        question["answers"] = Value::Array(answers);
        questions.push(question);
    }

    meta.as_object_mut().expect("meta").remove("questions");
    json!({ "meta": meta, "questions": questions })
}

pub fn load(dir: &str) -> usize {
    let text = assemble(std::path::Path::new(dir)).to_string();
    let data: RawData = serde_json::from_str(&text).expect("game data");
    PAYLOAD.set(text).ok();
    let questions: Vec<Question> = data
        .questions
        .into_iter()
        .filter(|q| !q.secret)
        .map(|q| {
            let lookup = build_lookup(
                &q.id,
                q.answers
                    .iter()
                    .map(|a| (a.name.clone(), a.aliases.clone())),
            );
            Question {
                prompt: q.prompt,
                short: q.short,
                answers: q.answers,
                lookup,
            }
        })
        .collect();
    let count = questions.len();
    TRIVIA.set(questions).ok();
    count
}

fn trivia() -> &'static Vec<Question> {
    TRIVIA.get().expect("questions loaded")
}

fn now() -> i64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_millis() as i64
}

struct Player {
    id: String,
    name: String,
    lives: i64,
    eliminated: bool,
}

struct Log {
    t: i64,
    message: String,
    kind: &'static str,
    tier: Option<u8>,
}

struct Settings {
    max_players: i64,
    lives: i64,
    fuse_seconds: i64,
}

struct Room {
    code: String,
    host_id: Option<String>,
    settings: Settings,
    phase: &'static str,
    players: Vec<Player>,
    order: Vec<String>,
    current_id: Option<String>,
    question: Option<usize>,
    used: HashSet<String>,
    queue: Vec<usize>,
    last_question_idx: i64,
    prompt_seq: i64,
    fuse_ends_at: i64,
    fuse_total_ms: i64,
    cooldown_until: i64,
    log: Vec<Log>,
    winner_id: Option<String>,
    typing: Option<(String, String)>,
}

impl Room {
    fn player(&self, id: &str) -> Option<&Player> {
        self.players.iter().find(|p| p.id == id)
    }
    fn player_mut(&mut self, id: &str) -> Option<&mut Player> {
        self.players.iter_mut().find(|p| p.id == id)
    }
    fn active(&self) -> Vec<&Player> {
        self.order
            .iter()
            .filter_map(|id| self.player(id))
            .filter(|p| !p.eliminated)
            .collect()
    }
    fn active_count(&self) -> usize {
        self.active().len()
    }
}

#[derive(Default)]
pub struct Hub {
    rooms: HashMap<String, Room>,
    conns: HashMap<String, UnboundedSender<String>>,
    at: HashMap<String, String>,
}

pub fn connect(hub: &mut Hub, id: &str, tx: UnboundedSender<String>) {
    hub.conns.insert(id.to_string(), tx);
    send(hub, id, &json!({ "t": "hello", "id": id }));
}

pub fn disconnect(hub: &mut Hub, id: &str) {
    leave(hub, id);
    hub.conns.remove(id);
}

fn send(hub: &Hub, id: &str, msg: &Value) {
    if let Some(tx) = hub.conns.get(id) {
        let _ = tx.send(msg.to_string());
    }
}

fn to_room(hub: &Hub, code: &str, msg: &Value) {
    let text = msg.to_string();
    if let Some(room) = hub.rooms.get(code) {
        for p in &room.players {
            if let Some(tx) = hub.conns.get(&p.id) {
                let _ = tx.send(text.clone());
            }
        }
    }
}

fn make_code(hub: &Hub) -> String {
    let mut rng = rand::rng();
    loop {
        let code: String = (0..4)
            .map(|_| CODE_CHARS[rng.random_range(0..CODE_CHARS.len())] as char)
            .collect();
        if !hub.rooms.contains_key(&code) {
            return code;
        }
    }
}

fn clamp_int(v: &Value, min: i64, max: i64, fallback: i64) -> i64 {
    let n = v
        .as_i64()
        .or_else(|| v.as_f64().map(|f| f.trunc() as i64))
        .or_else(|| {
            v.as_str()
                .and_then(|s| s.trim().parse::<f64>().ok())
                .map(|f| f.trunc() as i64)
        });
    match n {
        Some(n) => n.clamp(min, max),
        None => fallback,
    }
}

fn clean_name(v: &Value) -> String {
    v.as_str()
        .unwrap_or("")
        .chars()
        .filter(|c| !c.is_control() && *c != '\u{7f}')
        .collect::<String>()
        .trim()
        .chars()
        .take(18)
        .collect()
}

fn shuffled(len: usize) -> Vec<usize> {
    let mut out: Vec<usize> = (0..len).collect();
    out.shuffle(&mut rand::rng());
    out
}

fn add_log(room: &mut Room, message: String, kind: &'static str, tier: Option<u8>) {
    room.log.push(Log {
        t: now(),
        message,
        kind,
        tier,
    });
    if room.log.len() > 60 {
        let cut = room.log.len() - 60;
        room.log.drain(..cut);
    }
}

fn public_state(room: &Room) -> Value {
    let players: Vec<Value> = room
        .players
        .iter()
        .map(|p| {
            json!({
                "id": p.id,
                "name": p.name,
                "lives": p.lives,
                "eliminated": p.eliminated,
                "isHost": Some(&p.id) == room.host_id.as_ref(),
            })
        })
        .collect();
    let prompt = room.question.map(|idx| {
        let q = &trivia()[idx];
        json!({
            "text": q.prompt,
            "short": q.short,
            "answerCount": q.answers.len(),
            "seq": room.prompt_seq,
        })
    });
    let log: Vec<Value> = room
        .log
        .iter()
        .skip(room.log.len().saturating_sub(24))
        .map(|e| json!({ "t": e.t, "message": e.message, "kind": e.kind, "tier": e.tier }))
        .collect();
    json!({
        "t": "state",
        "code": room.code,
        "phase": room.phase,
        "hostId": room.host_id,
        "settings": {
            "maxPlayers": room.settings.max_players,
            "lives": room.settings.lives,
            "fuseSeconds": room.settings.fuse_seconds,
        },
        "players": players,
        "order": room.order,
        "currentId": room.current_id,
        "prompt": prompt,
        "usedCount": room.used.len(),
        "cooldownRemainingMs": (room.cooldown_until - now()).max(0),
        "log": log,
        "winnerId": room.winner_id,
    })
}

fn broadcast(hub: &Hub, code: &str) {
    if let Some(room) = hub.rooms.get(code) {
        to_room(hub, code, &public_state(room));
    }
}

fn clear_typing(hub: &mut Hub, code: &str) {
    let had = hub
        .rooms
        .get_mut(code)
        .map(|room| room.typing.take().is_some())
        .unwrap_or(false);
    if had {
        to_room(hub, code, &json!({ "t": "typing", "id": null, "text": "" }));
    }
}

fn next_active(room: &Room, from_id: &str) -> Option<String> {
    let active = room.active();
    if active.len() < 2 {
        return active.first().map(|p| p.id.clone());
    }
    let start = room.order.iter().position(|id| id == from_id).unwrap_or(0);
    for step in 1..=room.order.len() {
        let id = &room.order[(start + step) % room.order.len()];
        if let Some(p) = room.player(id) {
            if !p.eliminated {
                return Some(p.id.clone());
            }
        }
    }
    active.first().map(|p| p.id.clone())
}

fn next_prompt(hub: &mut Hub, code: &str, start_id: &str) {
    clear_typing(hub, code);
    let Some(room) = hub.rooms.get_mut(code) else {
        return;
    };
    if room.queue.is_empty() {
        room.queue = shuffled(trivia().len());
    }
    let mut idx = room.queue.remove(0);
    if !room.queue.is_empty() && idx as i64 == room.last_question_idx {
        room.queue.push(idx);
        idx = room.queue.remove(0);
    }
    room.last_question_idx = idx as i64;
    room.question = Some(idx);
    room.used.clear();
    room.prompt_seq += 1;
    room.fuse_total_ms = if room.settings.fuse_seconds > 0 {
        room.settings.fuse_seconds * 1000
    } else {
        FUSE_MIN_MS + rand::rng().random_range(0..=(FUSE_MAX_MS - FUSE_MIN_MS))
    };
    room.cooldown_until = now() + TOPIC_COOLDOWN_MS;
    room.fuse_ends_at = room.cooldown_until + room.fuse_total_ms;
    room.current_id = Some(start_id.to_string());
}

fn end_game(hub: &mut Hub, code: &str) {
    clear_typing(hub, code);
    let Some(room) = hub.rooms.get_mut(code) else {
        return;
    };
    room.phase = "finished";
    let active = room.active();
    room.winner_id = if active.len() == 1 {
        Some(active[0].id.clone())
    } else {
        None
    };
    match room.winner_id.clone() {
        Some(id) => {
            let name = room.player(&id).map(|p| p.name.clone()).unwrap_or_default();
            add_log(
                room,
                format!("{name} is the last one connected."),
                "win",
                None,
            );
        }
        None => add_log(room, "The table is empty.".into(), "win", None),
    }
    broadcast(hub, code);
}

fn pass_turn(hub: &mut Hub, code: &str, from_id: &str) {
    clear_typing(hub, code);
    let Some(room) = hub.rooms.get(code) else {
        return;
    };
    let exhausted = room
        .question
        .map(|idx| room.used.len() >= trivia()[idx].answers.len())
        .unwrap_or(false);
    let next = next_active(room, from_id);
    let Some(next) = next else {
        return end_game(hub, code);
    };
    if exhausted {
        let room = hub.rooms.get_mut(code).unwrap();
        add_log(
            room,
            "The answer pool was exhausted - new prompt.".into(),
            "prompt",
            None,
        );
        next_prompt(hub, code, &next);
        broadcast(hub, code);
        return;
    }
    if hub.rooms[code].active_count() < 2 {
        return end_game(hub, code);
    }
    let room = hub.rooms.get_mut(code).unwrap();
    if room.fuse_ends_at - now() < FUSE_FLOOR_MS {
        room.fuse_ends_at = now() + FUSE_FLOOR_MS;
        room.fuse_total_ms = FUSE_FLOOR_MS;
    }
    room.current_id = Some(next);
    broadcast(hub, code);
}

fn drop_packet(hub: &mut Hub, code: &str) {
    let Some(room) = hub.rooms.get_mut(code) else {
        return;
    };
    if room.phase != "playing" {
        return;
    }
    let Some(current) = room.current_id.clone() else {
        return;
    };
    let Some(p) = room.player_mut(&current) else {
        return;
    };
    if p.eliminated {
        return;
    }
    p.lives -= 1;
    let name = p.name.clone();
    let dead = p.lives <= 0;
    if dead {
        p.eliminated = true;
    }
    add_log(
        room,
        format!("{name} held the packet when it dropped."),
        "drop",
        None,
    );
    if dead {
        add_log(room, format!("{name} is out of hearts."), "out", None);
    }
    if room.active_count() <= 1 {
        return end_game(hub, code);
    }
    let next = next_active(room, &current).unwrap_or(current);
    next_prompt(hub, code, &next);
    let room = hub.rooms.get_mut(code).unwrap();
    let prompt = room
        .question
        .map(|i| trivia()[i].prompt.clone())
        .unwrap_or_default();
    add_log(room, format!("New prompt: {prompt}"), "prompt", None);
    broadcast(hub, code);
}

fn start_game(hub: &mut Hub, code: &str) -> Value {
    clear_typing(hub, code);
    let Some(room) = hub.rooms.get_mut(code) else {
        return json!({ "ok": false, "message": "Room not found." });
    };
    if (room.players.len() as i64) < MIN_PLAYERS {
        return json!({ "ok": false, "message": "Need at least 2 players." });
    }
    let lives = room.settings.lives;
    for p in room.players.iter_mut() {
        p.lives = lives;
        p.eliminated = false;
    }
    room.phase = "playing";
    let mut ids: Vec<String> = room.players.iter().map(|p| p.id.clone()).collect();
    ids.shuffle(&mut rand::rng());
    room.order = ids;
    room.winner_id = None;
    room.prompt_seq = 0;
    room.last_question_idx = -1;
    room.queue = shuffled(trivia().len());
    room.used.clear();
    room.log.clear();
    let first = room.order[0].clone();
    next_prompt(hub, code, &first);
    let room = hub.rooms.get_mut(code).unwrap();
    let name = room
        .player(&first)
        .map(|p| p.name.clone())
        .unwrap_or_default();
    add_log(
        room,
        format!("Game started. {name} holds the packet."),
        "start",
        None,
    );
    broadcast(hub, code);
    json!({ "ok": true })
}

fn leave(hub: &mut Hub, id: &str) {
    let Some(code) = hub.at.remove(id) else {
        return;
    };
    let Some(room) = hub.rooms.get_mut(&code) else {
        return;
    };
    let Some(p) = room.player(id) else { return };
    let name = p.name.clone();
    let was_current = room.current_id.as_deref() == Some(id);
    let old_index = room.order.iter().position(|x| x == id).unwrap_or(0);
    if room.typing.as_ref().map(|t| t.0 == id).unwrap_or(false) {
        clear_typing(hub, &code);
    }
    let room = hub.rooms.get_mut(&code).unwrap();
    room.players.retain(|p| p.id != id);
    room.order.retain(|x| x != id);
    if room.host_id.as_deref() == Some(id) {
        room.host_id = room.players.first().map(|p| p.id.clone());
        if let Some(host) = room.host_id.clone() {
            let host_name = room
                .player(&host)
                .map(|p| p.name.clone())
                .unwrap_or_default();
            add_log(room, format!("{host_name} is now the host."), "info", None);
        }
    }
    if room.phase == "playing" {
        if was_current && !room.order.is_empty() {
            for step in 0..room.order.len() {
                let candidate = room.order[(old_index + step) % room.order.len()].clone();
                if room
                    .player(&candidate)
                    .map(|p| !p.eliminated)
                    .unwrap_or(false)
                {
                    room.current_id = Some(candidate);
                    break;
                }
            }
        }
        if room.active_count() < 2 {
            end_game(hub, &code);
        }
    }
    let room = hub.rooms.get_mut(&code).unwrap();
    if room.players.is_empty() {
        hub.rooms.remove(&code);
        return;
    }
    add_log(room, format!("{name} left the room."), "leave", None);
    broadcast(hub, &code);
}

pub fn handle(hub: &mut Hub, id: &str, text: &str) {
    let Ok(msg) = serde_json::from_str::<Value>(text) else {
        return;
    };
    let kind = msg["t"].as_str().unwrap_or("").to_string();
    let rid = msg.get("rid").cloned().unwrap_or(Value::Null);
    let ack = match kind.as_str() {
        "create" => create(hub, id, &msg),
        "join" => join(hub, id, &msg),
        "settings" => settings(hub, id, &msg),
        "start" => start(hub, id),
        "answer" => answer(hub, id, &msg),
        "typing" => {
            typing(hub, id, &msg);
            return;
        }
        "leave" => {
            leave(hub, id);
            json!({ "ok": true })
        }
        _ => return,
    };
    if !rid.is_null() {
        let mut out = ack;
        out["t"] = json!("ack");
        out["rid"] = rid;
        send(hub, id, &out);
    }
}

fn create(hub: &mut Hub, id: &str, msg: &Value) -> Value {
    if hub.at.contains_key(id) {
        return json!({ "ok": false, "message": "You are already in a room." });
    }
    let name = clean_name(&msg["name"]);
    if name.chars().count() < 2 {
        return json!({ "ok": false, "message": "Pick a name with at least 2 characters." });
    }
    let code = make_code(hub);
    let fuse_raw = clamp_int(&msg["fuseSeconds"], 0, 120, 0);
    let settings = Settings {
        max_players: clamp_int(&msg["maxPlayers"], MIN_PLAYERS, MAX_PLAYERS, MAX_PLAYERS),
        lives: clamp_int(&msg["lives"], 1, 10, 3),
        fuse_seconds: if fuse_raw >= 5 { fuse_raw } else { 0 },
    };
    let lives = settings.lives;
    let mut room = Room {
        code: code.clone(),
        host_id: Some(id.to_string()),
        settings,
        phase: "lobby",
        players: Vec::new(),
        order: Vec::new(),
        current_id: None,
        question: None,
        used: HashSet::new(),
        queue: Vec::new(),
        last_question_idx: -1,
        prompt_seq: 0,
        fuse_ends_at: 0,
        fuse_total_ms: 1,
        cooldown_until: 0,
        log: Vec::new(),
        winner_id: None,
        typing: None,
    };
    room.players.push(Player {
        id: id.to_string(),
        name: name.clone(),
        lives,
        eliminated: false,
    });
    add_log(&mut room, format!("{name} created the room."), "join", None);
    hub.rooms.insert(code.clone(), room);
    hub.at.insert(id.to_string(), code.clone());
    broadcast(hub, &code);
    json!({ "ok": true, "code": code })
}

fn join(hub: &mut Hub, id: &str, msg: &Value) -> Value {
    if hub.at.contains_key(id) {
        return json!({ "ok": false, "message": "You are already in a room." });
    }
    let code = msg["code"].as_str().unwrap_or("").trim().to_uppercase();
    let Some(room) = hub.rooms.get_mut(&code) else {
        return json!({ "ok": false, "message": "Room not found." });
    };
    if room.phase != "lobby" {
        return json!({ "ok": false, "message": "That game is already in progress." });
    }
    if room.players.len() as i64 >= room.settings.max_players {
        return json!({ "ok": false, "message": "That room is full." });
    }
    let name = clean_name(&msg["name"]);
    if name.chars().count() < 2 {
        return json!({ "ok": false, "message": "Pick a name with at least 2 characters." });
    }
    if room
        .players
        .iter()
        .any(|p| p.name.to_lowercase() == name.to_lowercase())
    {
        return json!({ "ok": false, "message": "That name is already in the room." });
    }
    let lives = room.settings.lives;
    room.players.push(Player {
        id: id.to_string(),
        name: name.clone(),
        lives,
        eliminated: false,
    });
    add_log(room, format!("{name} joined the room."), "join", None);
    hub.at.insert(id.to_string(), code.clone());
    broadcast(hub, &code);
    json!({ "ok": true, "code": code })
}

fn settings(hub: &mut Hub, id: &str, msg: &Value) -> Value {
    let Some(code) = hub.at.get(id).cloned() else {
        return json!({ "ok": false, "message": "Room not found." });
    };
    let Some(room) = hub.rooms.get_mut(&code) else {
        return json!({ "ok": false, "message": "Room not found." });
    };
    if room.host_id.as_deref() != Some(id) {
        return json!({ "ok": false, "message": "Only the host can change settings." });
    }
    if room.phase != "lobby" {
        return json!({ "ok": false, "message": "Settings are locked during a game." });
    }
    room.settings.max_players = (room.players.len() as i64).max(clamp_int(
        &msg["maxPlayers"],
        MIN_PLAYERS,
        MAX_PLAYERS,
        room.settings.max_players,
    ));
    room.settings.lives = clamp_int(&msg["lives"], 1, 10, room.settings.lives);
    let fuse_raw = clamp_int(&msg["fuseSeconds"], 0, 120, room.settings.fuse_seconds);
    room.settings.fuse_seconds = if fuse_raw >= 5 { fuse_raw } else { 0 };
    broadcast(hub, &code);
    json!({ "ok": true })
}

fn start(hub: &mut Hub, id: &str) -> Value {
    let Some(code) = hub.at.get(id).cloned() else {
        return json!({ "ok": false, "message": "Room not found." });
    };
    let Some(room) = hub.rooms.get(&code) else {
        return json!({ "ok": false, "message": "Room not found." });
    };
    if room.host_id.as_deref() != Some(id) {
        return json!({ "ok": false, "message": "Only the host can start." });
    }
    if room.phase == "playing" {
        return json!({ "ok": false, "message": "The game is already running." });
    }
    start_game(hub, &code)
}

fn typing(hub: &mut Hub, id: &str, msg: &Value) {
    let Some(code) = hub.at.get(id).cloned() else {
        return;
    };
    let Some(room) = hub.rooms.get_mut(&code) else {
        return;
    };
    if room.phase != "playing" || room.current_id.as_deref() != Some(id) {
        return;
    }
    let text: String = msg["text"]
        .as_str()
        .unwrap_or("")
        .chars()
        .take(80)
        .collect();
    room.typing = Some((id.to_string(), text.clone()));
    to_room(
        hub,
        &code,
        &json!({ "t": "typing", "id": id, "text": text }),
    );
}

fn answer(hub: &mut Hub, id: &str, msg: &Value) -> Value {
    let Some(code) = hub.at.get(id).cloned() else {
        return json!({ "ok": false, "message": "Room not found." });
    };
    let Some(room) = hub.rooms.get_mut(&code) else {
        return json!({ "ok": false, "message": "Room not found." });
    };
    if room.phase != "playing" {
        return json!({ "ok": false, "message": "The game is not running." });
    }
    if now() < room.cooldown_until {
        return json!({ "ok": false, "message": "New topic just started. Wait a moment." });
    }
    if room.current_id.as_deref() != Some(id) {
        return json!({ "ok": false, "message": "It is not your turn." });
    }
    let text: String = msg["text"]
        .as_str()
        .unwrap_or("")
        .trim()
        .chars()
        .take(80)
        .collect();
    if text.is_empty() {
        return json!({ "ok": false, "message": "Type an answer first." });
    }
    let question = &trivia()[room.question.unwrap()];
    let Some(found) = find_answer(&question.lookup, &text) else {
        return json!({ "ok": false, "message": "Not a valid answer for this prompt." });
    };
    let found = &question.answers[found];
    if room.used.contains(&found.id) {
        return json!({ "ok": false, "message": "That answer has already been used this round." });
    }
    room.used.insert(found.id.clone());
    let player_name = room.player(id).map(|p| p.name.clone()).unwrap_or_default();
    let answer_name = found.name.clone();
    let tier = found.tier;
    add_log(
        room,
        format!("{player_name} passed with \u{201c}{answer_name}\u{201d}."),
        "answer",
        Some(tier),
    );
    pass_turn(hub, &code, id);
    if hub.rooms.get(&code).map(|r| r.phase) == Some("playing") {
        broadcast(hub, &code);
    }
    json!({ "ok": true, "answer": answer_name, "tier": tier })
}

pub fn tick(hub: &mut Hub) {
    let codes: Vec<String> = hub
        .rooms
        .iter()
        .filter(|(_, r)| r.phase == "playing")
        .map(|(c, _)| c.clone())
        .collect();
    let at = now();
    for code in codes {
        let room = &hub.rooms[&code];
        if at >= room.fuse_ends_at {
            drop_packet(hub, &code);
        } else {
            let msg = json!({
                "t": "tick",
                "remainingMs": (room.fuse_ends_at - at).max(0),
                "totalMs": room.fuse_total_ms.max(1),
                "cooldownRemainingMs": (room.cooldown_until - at).max(0),
                "currentId": room.current_id,
                "phase": room.phase,
            });
            to_room(hub, &code, &msg);
        }
    }
}

pub fn payload() -> &'static str {
    PAYLOAD.get().expect("game data loaded")
}
