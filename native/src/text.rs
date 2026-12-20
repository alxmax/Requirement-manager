// implements: ARCH-SECTIONS-068
// implements: ARCH-ACVERIFY-019
use pyo3::prelude::*;

fn space(c: char) -> bool {
    c.is_whitespace() || ('\u{1c}'..='\u{1f}').contains(&c)
}

/// Python supplies splitlines(), which includes Unicode line separators.
#[pyfunction]
pub fn body_lines(lines: Vec<String>) -> Vec<(bool, String)> {
    let mut fence = None;
    let mut out = Vec::new();
    for line in lines {
        let s = line.trim_matches(space);
        if s.starts_with("```") || s.starts_with("~~~") {
            let marker = s.as_bytes()[0];
            let n = s.bytes().take_while(|&b| b == marker).count();
            match fence {
                None => fence = Some((marker, n)),
                Some((ch, size)) if marker == ch && n >= size && n == s.len() => fence = None,
                _ => {}
            }
            continue;
        }
        if fence.is_some() || (s.len() >= 3 && s.bytes().all(|b| b == b'-')) {
            continue;
        }
        out.push((s.starts_with("## "), line));
    }
    out
}

/// Fold continuation lines. Defer non-ASCII label boundaries to Python's
/// Unicode regex, whose character tables depend on the interpreter.
#[pyfunction]
pub fn criteria(lines: Vec<String>) -> Option<Vec<(String, String)>> {
    let mut blocks: Vec<(String, String)> = Vec::new();
    for line in lines {
        let mut label = "";
        if let Some(tail) = line
            .strip_prefix("CASE-")
            .or_else(|| line.strip_prefix("AC-"))
        {
            let digits = tail.bytes().take_while(u8::is_ascii_digit).count();
            let next = tail.as_bytes().get(digits);
            if next.is_some_and(|b| !b.is_ascii()) {
                return None;
            }
            if digits > 0 && !next.is_some_and(|b| b.is_ascii_alphanumeric() || *b == b'_') {
                label = &line[..line.len() - tail.len() + digits];
            }
        }
        if !label.is_empty() {
            blocks.push((label.into(), line[label.len()..].into()));
        } else if let Some(bullet) = line.strip_prefix("- ") {
            blocks.push((String::new(), bullet.into()));
        } else if !line.is_empty() {
            if let Some((_, raw)) = blocks.last_mut() {
                raw.push(' ');
                raw.push_str(&line);
            }
        }
    }
    Some(blocks)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn fence_length_and_separator() {
        let lines = ["~~~~", "~~~", "## hidden", "~~~~", "---", "## Cases"];
        assert_eq!(
            body_lines(lines.map(String::from).to_vec()),
            vec![(true, "## Cases".into())]
        );
    }
    #[test]
    fn folds_legacy_and_bullets() {
        let lines = ["AC-9", "Given", "CASE-2x", "- demo"];
        assert_eq!(
            criteria(lines.map(String::from).to_vec()).unwrap(),
            vec![
                ("AC-9".into(), " Given CASE-2x".into()),
                ("".into(), "demo".into())
            ]
        );
        assert!(criteria(vec!["CASE-٢".into()]).is_none());
    }
}
