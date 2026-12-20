// implements: ARCH-SCAN-002
// implements: REQ-SCAN-992
// implements: REQ-DESIGN-955
//! Mask in character offsets, matching Python even with multibyte comments.
use pyo3::prelude::*;

fn after(chars: &[char], start: usize, token: &[char]) -> Option<usize> {
    chars[start..]
        .windows(token.len())
        .position(|w| w == token)
        .map(|n| start + n + token.len())
}

fn literal(s: &[char], start: usize, design: bool) -> usize {
    let quote = s[start];
    let mut i = start + 1;
    let mut class = false;
    while i < s.len() {
        let c = s[i];
        if c == '\\' {
            i += 2;
        } else if c == quote && !class {
            return i + 1;
        } else {
            if quote == '/' {
                class = (class || c == '[') && c != ']';
            }
            i += 1;
        }
        if design && quote != '\x60' && s.get(i) == Some(&'\n') {
            return i + 1;
        }
    }
    s.len()
}

fn regex_before(prefix: &[char]) -> bool {
    let Some(last) = prefix
        .iter()
        .rposition(|c| !c.is_whitespace() && !('\u{1c}'..='\u{1f}').contains(c))
    else {
        return true;
    };
    if "(,=:[!&|?{};+-*%<>~^".contains(prefix[last]) {
        return true;
    }
    ["return", "typeof"].iter().any(|word| {
        let Some(k) = (last + 1).checked_sub(word.len()) else {
            return false;
        };
        prefix[k..=last].iter().copied().eq(word.chars())
            && (k == 0 || !(prefix[k - 1].is_alphanumeric() || prefix[k - 1] == '_'))
    })
}

#[derive(Default)]
enum State {
    #[default]
    Code,
    Triple(char),
    Comment,
}

fn visible(raw: &str, js: bool, state: &mut State) -> Option<String> {
    let s: Vec<char> = raw.chars().collect();
    let mut out = s.clone();
    let mut i = match *state {
        State::Code => 0,
        State::Comment => {
            let Some(end) = after(&s, 0, &['*', '/']) else {
                return Some(raw.into());
            };
            end
        }
        State::Triple(q) => {
            let end = after(&s, 0, &[q; 3])?;
            out[..end].fill(' ');
            end
        }
    };
    *state = State::Code;
    while i < s.len() {
        let c = s[i];
        let tail = &s[i..];
        if (!js && c == '#') || (js && tail.starts_with(&['/', '/'])) {
            break;
        }
        if js && tail.starts_with(&['/', '*']) {
            let Some(end) = after(&s, i + 2, &['*', '/']) else {
                *state = State::Comment;
                break;
            };
            i = end;
            continue;
        }
        if c == '"' || c == '\'' || (js && (c == '\x60' || (c == '/' && regex_before(&s[..i])))) {
            let end = if !js && tail.starts_with(&[c; 3]) {
                after(&s, i + 3, &[c; 3]).unwrap_or_else(|| {
                    *state = State::Triple(c);
                    s.len()
                })
            } else {
                literal(&s, i, false)
            };
            out[i..end].fill(' ');
            i = end;
        } else {
            i += 1;
        }
    }
    Some(out.into_iter().collect())
}

/// Only a colon can introduce a standard tag. Always advance multiline
/// state, including lines which cannot produce a hit. Custom grammars ask
/// for all lines and run through the same Python parser.
#[pyfunction]
pub fn scan_lines(lines: Vec<String>, js: bool, all: bool) -> Vec<(usize, String)> {
    let mut state = State::Code;
    lines
        .iter()
        .enumerate()
        .filter_map(|(i, line)| {
            let masked = visible(line.trim_end_matches(['\r', '\n']), js, &mut state)?;
            (all || masked.contains(':')).then_some((i + 1, masked))
        })
        .collect()
}

/// Brace analysis hides comments as well as literals and preserves newlines.
#[pyfunction]
pub fn design_mask(src: &str) -> String {
    let s: Vec<char> = src.chars().collect();
    let mut out = s.clone();
    let mut i = 0;
    while i < s.len() {
        let tail = &s[i..];
        let end = if tail.starts_with(&['/', '/']) {
            after(&s, i + 2, &['\n']).unwrap_or(s.len())
        } else if tail.starts_with(&['/', '*']) {
            after(&s, i + 2, &['*', '/']).unwrap_or(s.len())
        } else if matches!(s[i], '"' | '\'' | '\x60') {
            literal(&s, i, true)
        } else {
            i += 1;
            continue;
        };
        for c in &mut out[i..end] {
            if *c != '\n' {
                *c = ' ';
            }
        }
        i = end;
    }
    out.into_iter().collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn multiline_state_before_filtering() {
        let lines = ["\"\"\"", "hidden: x", "\"\"\" # keep: yes"];
        assert_eq!(
            scan_lines(lines.map(String::from).to_vec(), false, false),
            vec![(3, "    # keep: yes".into())]
        );
    }
    #[test]
    fn js_regex_and_comment() {
        let lines = ["return /x[/:]/; /*", "a: 'b' */ 'c:d'"];
        assert_eq!(
            scan_lines(lines.map(String::from).to_vec(), true, false),
            vec![(2, "a: 'b' */      ".into())]
        );
    }
    #[test]
    fn preserves_unicode_offsets() {
        assert_eq!(design_mask("é /*α\n*/ {}"), "é    \n   {}");
    }
}
