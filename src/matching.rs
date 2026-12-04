use std::collections::HashMap;
use unicode_normalization::UnicodeNormalization;

const ARTICLES: [&str; 3] = ["a", "an", "the"];

const SUBS: [(&str, &str); 11] = [
    ("c++", " cpp "),
    ("c#", " csharp "),
    ("f#", " fsharp "),
    ("q#", " qsharp "),
    ("j#", " jsharp "),
    ("j++", " jpp "),
    ("c--", " cminusminus "),
    ("c*", " cstar "),
    ("f*", " fstar "),
    ("a+", " aplus "),
    ("&", " and "),
];

pub fn norm(value: &str) -> String {
    let mut x: String = value
        .to_lowercase()
        .nfd()
        .filter(|c| !matches!(c, '\u{300}'..='\u{36f}'))
        .collect();
    for (from, to) in SUBS {
        if x.contains(from) {
            x = x.replace(from, to);
        }
    }
    let cleaned: String = x
        .chars()
        .filter(|c| !matches!(c, '\'' | '\u{2019}' | '`'))
        .map(|c| if c.is_ascii_alphanumeric() { c } else { ' ' })
        .collect();
    let words: Vec<&str> = cleaned.split_whitespace().collect();
    if words.len() == 1 && words[0] == "a" {
        return "a".to_string();
    }
    words
        .into_iter()
        .filter(|w| !ARTICLES.contains(w))
        .collect::<Vec<_>>()
        .join(" ")
}

pub fn compact(s: &str) -> String {
    s.split_whitespace().collect()
}

fn noise_words(question_id: &str) -> &'static [&'static [&'static str]] {
    match question_id {
        "browser" => &[&["web", "browser"], &["browser"]],
        "language" => &[&["programming", "language"], &["language"]],
        "distro" => &[
            &["linux", "distribution"],
            &["distribution"],
            &["distro"],
            &["linux"],
        ],
        "kernel" => &[&["operating", "system", "kernel"], &["kernel"]],
        "os" => &[&["operating", "system"], &["os"]],
        "hardware" => &[
            &["device", "manufacturer"],
            &["device", "maker"],
            &["devices"],
            &["device"],
            &["manufacturer"],
            &["manufacturers"],
            &["corporation"],
            &["company"],
            &["technologies"],
            &["technology"],
            &["electronics"],
            &["group"],
            &["incorporated"],
            &["inc"],
            &["ltd"],
            &["limited"],
            &["gmbh"],
            &["corp"],
        ],
        "netdevice" => &[
            &["network", "device", "manufacturer"],
            &["network", "equipment", "manufacturer"],
            &["network", "hardware", "manufacturer"],
            &["network", "device"],
            &["network", "equipment"],
            &["networking"],
            &["network"],
            &["manufacturer"],
            &["device"],
            &["equipment"],
            &["systems"],
            &["technologies"],
            &["technology"],
            &["networks"],
            &["corporation"],
            &["company"],
            &["inc"],
            &["ltd"],
            &["corp"],
        ],
        "hosting" => &[
            &["web", "hosting", "provider"],
            &["web", "hosting", "service"],
            &["web", "hosting"],
            &["hosting", "provider"],
            &["hosting"],
            &["provider"],
            &["services"],
            &["service"],
            &["incorporated"],
            &["inc"],
            &["llc"],
            &["ltd"],
            &["company"],
            &["cloud"],
        ],
        _ => &[],
    }
}

pub fn strip_noise(s: &str, question_id: &str) -> String {
    let mut words: Vec<&str> = s.split(' ').filter(|w| !w.is_empty()).collect();
    let noise = noise_words(question_id);
    let mut changed = true;
    while changed {
        changed = false;
        for phrase in noise {
            if words.len() <= phrase.len() {
                continue;
            }
            if words[words.len() - phrase.len()..] == **phrase {
                words.truncate(words.len() - phrase.len());
                changed = true;
            }
            if words.len() > phrase.len() && words[..phrase.len()] == **phrase {
                words.drain(..phrase.len());
                changed = true;
            }
        }
    }
    words.join(" ")
}

pub fn damerau(a: &[u8], b: &[u8], max: usize) -> usize {
    if a.len().abs_diff(b.len()) > max {
        return max + 1;
    }
    let rows = a.len() + 1;
    let cols = b.len() + 1;
    let mut d = vec![0usize; rows * cols];
    for i in 0..rows {
        d[i * cols] = i;
    }
    for j in 0..cols {
        d[j] = j;
    }
    for i in 1..rows {
        let mut row_min = usize::MAX;
        for j in 1..cols {
            let cost = if a[i - 1] == b[j - 1] { 0 } else { 1 };
            let mut v = (d[(i - 1) * cols + j] + 1)
                .min(d[i * cols + j - 1] + 1)
                .min(d[(i - 1) * cols + j - 1] + cost);
            if i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1] {
                v = v.min(d[(i - 2) * cols + j - 2] + 1);
            }
            d[i * cols + j] = v;
            row_min = row_min.min(v);
        }
        if row_min > max {
            return max + 1;
        }
    }
    d[a.len() * cols + b.len()]
}

pub struct Lookup {
    index: HashMap<String, usize>,
    keys: Vec<(String, usize)>,
    question_id: String,
}

fn without_linux(n: &str) -> String {
    let mut words: Vec<String> = n.split(' ').map(|w| w.to_string()).collect();
    for i in 0..words.len() {
        if words[i] == "gnu" && words.get(i + 1).map(|w| w == "linux").unwrap_or(false) {
            words[i].clear();
            words[i + 1].clear();
        }
    }
    for w in words.iter_mut() {
        if w == "linux" {
            w.clear();
        }
    }
    words.join(" ").trim().to_string()
}

fn keys_for(name: &str, aliases: &[String], question_id: &str) -> Vec<String> {
    let mut keys: Vec<String> = Vec::new();
    let push = |keys: &mut Vec<String>, key: String| {
        if !key.is_empty() && !keys.contains(&key) {
            keys.push(key);
        }
    };
    for value in std::iter::once(name).chain(aliases.iter().map(|a| a.as_str())) {
        let n = norm(value);
        if n.is_empty() {
            continue;
        }
        push(&mut keys, n.clone());
        if n.len() >= 4 {
            push(&mut keys, compact(&n));
        }
        let stripped = strip_noise(&n, question_id);
        if stripped != n && stripped.len() >= 2 {
            push(&mut keys, stripped);
        }
        if question_id == "distro" {
            let no_linux = without_linux(&n);
            if no_linux != n && no_linux.len() >= 2 {
                push(&mut keys, no_linux);
            }
        }
    }
    keys
}

pub fn build_lookup(
    question_id: &str,
    answers: impl Iterator<Item = (String, Vec<String>)>,
) -> Lookup {
    let mut lookup = Lookup {
        index: HashMap::new(),
        keys: Vec::new(),
        question_id: question_id.to_string(),
    };
    for (i, (name, aliases)) in answers.enumerate() {
        for key in keys_for(&name, &aliases, question_id) {
            if !lookup.index.contains_key(&key) {
                lookup.index.insert(key.clone(), i);
                lookup.keys.push((key, i));
            }
        }
    }
    lookup
}

fn strip_version(n: &str) -> String {
    let mut words: Vec<&str> = n.split(' ').filter(|w| !w.is_empty()).collect();
    while words.len() > 1
        && words
            .last()
            .map(|w| w.chars().all(|c| c.is_ascii_digit()))
            .unwrap_or(false)
    {
        words.pop();
    }
    words.join(" ")
}

pub fn find_answer(lookup: &Lookup, input: &str) -> Option<usize> {
    let n = norm(input);
    if n.is_empty() {
        return None;
    }
    if let Some(i) = lookup.index.get(&n) {
        return Some(*i);
    }
    let stripped = strip_noise(&n, &lookup.question_id);
    if !stripped.is_empty() {
        if let Some(i) = lookup.index.get(&stripped) {
            return Some(*i);
        }
    }
    let c = compact(&n);
    if c.len() >= 4 {
        if let Some(i) = lookup.index.get(&c) {
            return Some(*i);
        }
    }
    let no_version = strip_version(&n);
    if no_version != n && no_version.len() >= 3 {
        if let Some(i) = lookup.index.get(&no_version) {
            return Some(*i);
        }
        if let Some(i) = lookup.index.get(&compact(&no_version)) {
            return Some(*i);
        }
    }
    let mut candidates = vec![n.clone()];
    if !stripped.is_empty() && stripped != n {
        candidates.push(stripped);
    }
    let mut best = None;
    let mut best_dist = 99;
    for candidate in candidates {
        if candidate.len() < 5 {
            continue;
        }
        let max = if candidate.len() >= 9 { 2 } else { 1 };
        let cb = candidate.as_bytes();
        for (key, i) in &lookup.keys {
            let kb = key.as_bytes();
            if kb.len() < 4 || kb.len().abs_diff(cb.len()) > max {
                continue;
            }
            if kb[0] != cb[0] && cb.len() < 8 {
                continue;
            }
            let dist = damerau(cb, kb, max);
            if dist <= max && dist < best_dist {
                best = Some(*i);
                best_dist = dist;
                if dist == 1 {
                    break;
                }
            }
        }
        if best_dist == 1 {
            break;
        }
    }
    best
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn normalization() {
        assert_eq!(norm("C++"), "cpp");
        assert_eq!(norm("C#"), "csharp");
        assert_eq!(norm("J++"), "jpp");
        assert_eq!(norm("A+"), "aplus");
        assert_eq!(norm("AT&T"), "at and t");
        assert_eq!(norm("Node.js"), "node js");
        assert_eq!(norm("The Elder Scrolls"), "elder scrolls");
        assert_eq!(norm("Mozilla Firefox"), "mozilla firefox");
        assert_eq!(norm("Zürich"), "zurich");
        assert_eq!(norm("O'Reilly"), "oreilly");
        assert_eq!(norm("  Debian   GNU/Linux  "), "debian gnu linux");
        assert_eq!(norm("!!!"), "");
        assert_eq!(compact("node js"), "nodejs");
    }

    #[test]
    fn noise() {
        assert_eq!(strip_noise("dell inc", "hardware"), "dell");
        assert_eq!(strip_noise("cisco systems", "netdevice"), "cisco");
        assert_eq!(strip_noise("arch linux", "distro"), "arch");
        assert_eq!(strip_noise("web browser opera", "browser"), "opera");
        assert_eq!(strip_noise("linux", "distro"), "linux");
        assert_eq!(strip_noise("hetzner", "hosting"), "hetzner");
    }

    #[test]
    fn distance() {
        assert_eq!(damerau(b"firefox", b"firefox", 2), 0);
        assert_eq!(damerau(b"frieofx", b"firefox", 2), 2);
        assert_eq!(damerau(b"xoferif", b"firefox", 2), 3);
        assert_eq!(damerau(b"fierfox", b"firefox", 2), 1);
        assert_eq!(damerau(b"debian", b"debain", 1), 1);
        assert_eq!(damerau(b"a", b"zzzzzz", 1), 2);
    }

    fn lookup() -> Lookup {
        let answers = vec![
            ("Mozilla Firefox".to_string(), vec!["firefox".to_string()]),
            ("Google Chrome".to_string(), vec![]),
            ("Internet Explorer".to_string(), vec!["ie".to_string()]),
        ];
        build_lookup("browser", answers.into_iter())
    }

    #[test]
    fn matching() {
        let l = lookup();
        assert_eq!(find_answer(&l, "Firefox"), Some(0));
        assert_eq!(find_answer(&l, "mozilla firefox"), Some(0));
        assert_eq!(find_answer(&l, "firefox browser"), Some(0));
        assert_eq!(find_answer(&l, "Firefox 115"), Some(0));
        assert_eq!(find_answer(&l, "fierfox"), Some(0));
        assert_eq!(find_answer(&l, "googlechrome"), Some(1));
        assert_eq!(find_answer(&l, "IE"), Some(2));
        assert_eq!(find_answer(&l, ""), None);
        assert_eq!(find_answer(&l, "safari"), None);
    }

    #[test]
    fn distro_keys() {
        let answers = vec![("Arch Linux".to_string(), vec![])];
        let l = build_lookup("distro", answers.into_iter());
        assert_eq!(find_answer(&l, "arch"), Some(0));
        assert_eq!(find_answer(&l, "Arch Linux"), Some(0));
    }
}
