"""Top-level definitions of a C or C++ file, for keying member drift.

`c_def_spans(path)` answers what `locks._py_def_spans` answers for Python:
`[(lead_line, first_line, last_line, name)]`, or None. Imported at call
time, only when a tagged member is a C or C++ file, so a repository with
none never loads it (ADR-0089).

A wrong span is a wrong drift signal, so the reading is narrow and gives up
early: comments, string and character literals and preprocessor lines are
blanked first; `namespace` and `extern "C"` blocks are read through; a
`class`/`struct`/`union`/`enum` body is one definition, as a Python class
is; a block whose header holds `(...)` and no top-level `=` is a function;
any other block is skipped whole. Braces that do not balance return None,
and the caller keeps the whole-file hash.
"""
# implements: ARCH-MEMBERDRIFT-027
# implements: REQ-MEMBERDRIFT-1140
import re
from bisect import bisect_left
from collections import Counter

C_EXTS = (".c", ".h", ".cc", ".cpp", ".cxx", ".hh", ".hpp", ".hxx", ".inl")

_TRANSPARENT_RE = re.compile(r"(?:\bnamespace\b[\w\s:]*|\bextern\s*)$")
_ARGS = r"(?:\s*<(?:[^<>()]|<[^<>()]*>)*>)?"     # template arguments after a name
_TYPE_RE = re.compile(
    r"^(?:template\s*<.*>\s*)?(?:typedef\s+)?(class|struct|union|enum)"
    r"(?:\s+class)?\s+(?:\w+\s+)*?([A-Za-z_]\w*" + _ARGS
    + r"(?:\s*::\s*\w+" + _ARGS + r")*)\s*"
    r"(?:final\s*)?(?::(?!:)[^{]*)?$", re.S)
_NAME_BEFORE_PAREN_RE = re.compile(
    r"((?:[A-Za-z_]\w*" + _ARGS + r"\s*::\s*)*"
    r"(?:~?[A-Za-z_]\w*|operator\s*[^\s(]+))\s*\($")
# an operator's symbols, swapped out so none reads as a bracket or an `=`
_OPERATOR_RE = re.compile(r"\boperator\s*(?:\(\s*\)|\[\s*\]|[^\s\w(\[]+)")
_HIDE = {ord(c): 0xE000 + i for i, c in enumerate("()<>[]=")}
_SHOW = {v: k for k, v in _HIDE.items()}
# written before a name with its own parentheses, and never the name
_SPECIFIER_RE = re.compile(
    r"\[\[.*?\]\]|\bdecltype\s*\(\s*auto\s*\)|\b(?:alignas|__attribute__|__declspec)"
    r"\s*\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)", re.S)
# a constructor's init list still open: `) : a_(x), b_` right before a `{`
_INIT_LIST_RE = re.compile(r"\)\s*(?:noexcept\s*)?:[^;{}]*[\w>]\s*$")
_CONTROL = frozenset(("if", "for", "while", "switch", "catch", "do", "else",
                      "return", "sizeof"))


# Match literals and comments in a single pass so neither opens the other.
# C++ raw strings can contain unescaped quotes and span several lines.
_C_TOKENS = re.compile(
    r'(?P<comment>//[^\n]*|/\*[\s\S]*?(?:\*/|\Z))'
    r'|R"(?P<delim>[^\s()\\]{0,16})\([\s\S]*?(?:\)(?P=delim)"|\Z)'
    r'|"(?:\\[\s\S]|[^"\\\n])*(?:"|$)'
    r"|(?P<number>(?<!\w)\d(?:'?\w)*)"   # first, so 1'000 opens no literal
    r"|(?:u8|[LuU])?'(?:\\[\s\S]|[^'\\\n])*(?:'|$)", re.M)


def c_visible(text, comments=True):  # implements: REQ-SCAN-992
    """Blank literals in place. Keep comments for tags, hide them for RM038."""
    def mask(m):
        if m.group("number") or comments and m.group("comment"):
            return m.group()
        # a `\` that ends a line still continues the macro it is in
        return re.sub(r"[^\n\\]|\\(?!\n)", " ", m.group())
    return _C_TOKENS.sub(mask, text)


def _mask_preprocessor(text):
    """Blank `#` lines and their backslash continuations, keeping newlines,
    so a brace inside a macro never moves the depth."""
    out, cont = [], False
    for line in text.split("\n"):
        if cont or line.lstrip().startswith("#"):
            cont = line.rstrip().endswith("\\")
            out.append(" " * len(line))
        else:
            out.append(line)
    return "\n".join(out)


def _top_level_text(header):
    """The header with every `(...)`/`[...]`/`<...>`-free top level kept,
    used only to look for a stray `=` outside the parameter list."""
    depth, out = 0, []
    for ch in header:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(ch)
    return "".join(out)


_TEMPLATE_HEAD_RE = re.compile(r"\btemplate\s*<(?:[^<>]|<[^<>]*>)*>")


def _function_name(header):
    """`(name, params)` when the header reads as a function definition:
    an identifier (qualified, a destructor or an operator) right before the
    first top-level `(`, not a control keyword, and no `=` outside the
    parentheses. None otherwise."""
    header = _OPERATOR_RE.sub(lambda m: m.group().translate(_HIDE), header)
    if "=" in _TEMPLATE_HEAD_RE.sub("", _top_level_text(header)):
        return None
    depth = 0
    for i, ch in enumerate(header):
        if ch == "(" and depth == 0:
            m = _NAME_BEFORE_PAREN_RE.search(header[:i + 1])
            if not m:
                return None
            name = re.sub(r"\s+", "", m.group(1)).translate(_SHOW)
            if name in _CONTROL:
                return None
            close, d = i, 0
            for j in range(i, len(header)):
                d += {"(": 1, ")": -1}.get(header[j], 0)
                if d == 0:
                    close = j
                    break
            params = re.sub(r"\s+", " ", header[i + 1:close]).strip()
            return name, params
        if ch in "(<[":
            depth += 1
        elif ch in ")>]":
            depth = max(0, depth - 1)
    return None


def _lead_line(lines, code, first):
    """The first line of the unbroken comment block right above `first`
    (1-based), or `first` itself; a blank line ends the block. `code` is
    `lines` with the comments blanked."""
    lead = first
    while lead > 1 and lines[lead - 2].strip() and not code[lead - 2].strip():
        lead -= 1
    return lead


def _blocks(masked):
    """Yield `(header_start, open_idx, close_idx, header)` for each block
    opened at the reading level, descending only into transparent ones.
    Raises ValueError when the braces do not balance."""
    stack, start = [], 0          # stack: True for a transparent block
    i, n = 0, len(masked)
    while i < n:
        ch = masked[i]
        if ch not in ";{}":
            i += 1
            continue
        if ch == "{":
            header = masked[start:i]
            if _INIT_LIST_RE.search(header):
                i = _match(masked, i) + 1   # `b_{2}`: part of the header
                continue
            if _TRANSPARENT_RE.search(header.strip()):
                stack.append(True)
            else:
                close = _match(masked, i)
                yield start, i, close, header
                i = close
        elif ch == "}":
            if not stack:
                raise ValueError("unbalanced")
            stack.pop()
        start = i + 1
        i += 1
    if stack:
        raise ValueError("unbalanced")


def _match(masked, idx):
    depth = 0
    for j in range(idx, len(masked)):
        if masked[j] == "{":
            depth += 1
        elif masked[j] == "}":
            depth -= 1
            if depth == 0:
                return j
    raise ValueError("unbalanced")


def c_def_spans(path):  # implements: REQ-MEMBERDRIFT-1140
    """`[(lead_line, first_line, last_line, name)]` for the top-level
    definitions of a C or C++ file, or None when it is not one, cannot be
    read, or its braces do not balance. An overloaded name is keyed with its
    parameter list, so two overloads never share a key."""
    if not path.lower().endswith(C_EXTS):
        return None
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            return c_def_spans_text(f.read())
    except OSError:
        return None


def mask_c(text):
    """`text` with preprocessor lines, comments and literals blanked, the
    newlines kept, so line numbers still hold."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return _mask_preprocessor(c_visible(text, comments=False))


# a body after a parameter list (`) const {`), a statement (an old-style definition
# puts its parameter types before the `{`), or a check the build makes
_DOES_RE = re.compile(r"\)[\w\s:<>,*&()\->]*\{|\b(?:return|if|for|while|switch|do|"
                      r"static_assert|_Static_assert)\b")
_ERROR_RE = re.compile(r"^[ \t]*#[ \t]*error\b", re.M)


def c_only_declares(path):  # implements: REQ-CANDIDATES-1222
    """True for a C or C++ file that holds names, types or data and no function."""
    try:
        with open(path, encoding="utf-8", errors="strict") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError):
        return False                     # not readable: say nothing about it
    return not (_ERROR_RE.search(c_visible(text, comments=False))
                or _DOES_RE.search(mask_c(text)))


def c_def_spans_text(text):  # implements: REQ-MEMBERDRIFT-1140
    """`c_def_spans` over source text already read."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    visible = c_visible(text, comments=False)
    masked, code = _mask_preprocessor(visible), visible.split("\n")
    lines = text.split("\n")
    # A line number is the count of newlines before an offset: one sorted list
    # and a bisect, not a rescan of the file from its start for every block.
    newlines = [m.start() for m in re.finditer("\n", masked)]
    found = []
    try:
        for start, _open, close, header in _blocks(masked):
            head = _SPECIFIER_RE.sub(" ", header).strip()
            if not head:
                continue
            t = _TYPE_RE.match(head)
            fn = None if t else _function_name(head)
            if not t and not fn:
                continue
            first_idx = start + (len(header) - len(header.lstrip()))
            first = bisect_left(newlines, first_idx) + 1
            last = bisect_left(newlines, close) + 1
            found.append((first, last, re.sub(r"\s+", "", t.group(2)) if t else fn[0],
                          None if t else fn[1]))
    except ValueError:
        return None
    names = Counter(f[2] for f in found)
    out = []
    for first, last, name, params in found:
        key = name
        if params is not None and names[name] > 1:
            key = "{}({})".format(name, params)
        out.append((_lead_line(lines, code, first), first, last, key))
    return out
