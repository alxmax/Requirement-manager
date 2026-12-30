"""What `init` reads before it drafts: the facts of one source file, which
files still need a draft, and the ids the drafts and their parents get."""
import ast, os, re, sys

from . import config as cfg
from .model import _as_list
from .orphans import _requirement_source, only_declares, untaggable_by_design
from .scan import _walk_files, read_source_text
from .tags import PROSE_EXTS, _is_code_file, _is_test_path, classify_prose, tagged_files


# ---------- facts of one source file ----------
# The extensions a draft can read FACTS from (docstrings, signatures). Every
# scannable code file is drafted regardless.
CANDIDATE_EXTS = (
    ".py", ".js", ".ts", ".tsx", ".jsx", ".mjs", ".cjs", ".mts", ".cts")


def _class_method_signatures(node):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """Public method signatures of a class body, as `def Class.method(args)`
    strings.

    The public surface of a class-based module IS its methods (httpx's
    _client.py hid 78 of them behind 3 module-level helpers)."""
    sigs = []
    for sub in node.body:
        if not isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if sub.name.startswith("_"):
            continue
        args = ", ".join(a.arg for a in sub.args.args if a.arg != "self")
        sigs.append("def {}.{}({})".format(node.name, sub.name, args))
    return sigs


def _py_facts(src):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """Module/symbol docstrings and top-level signatures via the stdlib `ast`.
    A SyntaxError/ValueError yields empty facts so one unparseable file (incl.
    a source with an embedded NUL byte, which ast.parse rejects with
    ValueError, not SyntaxError) never aborts the whole run."""
    facts = {"signatures": [], "docstrings": {}}
    try:
        tree = ast.parse(src.lstrip("\ufeff"))
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return facts
    mod_doc = ast.get_docstring(tree)
    if mod_doc and mod_doc.strip():
        facts["docstrings"]["module"] = mod_doc.strip().splitlines()[0][:200]
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            facts["signatures"].append("def {}({})".format(
                node.name, ", ".join(a.arg for a in node.args.args)))
        elif isinstance(node, ast.ClassDef):
            facts["signatures"].append("class {}".format(node.name))
            facts["signatures"].extend(_class_method_signatures(node))
        else:
            continue
        d = ast.get_docstring(node)
        if d and d.strip():
            facts["docstrings"][node.name] = d.strip().splitlines()[0][:200]
    return facts


def _js_facts(src):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """Best-effort JS/TS facts via regex (no stdlib JS parser): the leading
    block comment as the module doc, and top-level function/binding names."""
    facts = {"signatures": [], "docstrings": {}}
    # Leading block comment via plain string scan over a capped prefix — NOT a
    # regex. The old `/\*+(.*?)\*/` backtracks O(n^2) on a file opening with a
    # long run of `*` (a DoS on `init`); str.find is linear and cannot
    # backtrack. The leading `*`s of `/***` are stripped by the per-line
    # `.strip(" *")` below.
    head_src = src[:8000].lstrip("\ufeff").lstrip()
    if head_src.startswith("/*"):
        close = head_src.find("*/", 2)
        if close != -1:
            head = [ln.strip(" *")
                    for ln in head_src[2:close].strip().splitlines()
                    if ln.strip(" *")]
            if head:
                facts["docstrings"]["module"] = head[0][:200]
    names = re.findall(
        r"(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)", src)
    names += re.findall(
        r"(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=", src)
    facts["signatures"] = list(dict.fromkeys(names))   # dedupe, keep order
    return facts


def _file_facts(path, rel):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    src, _problem = read_source_text(path)
    if not src:   # unreadable, empty, or not decodable as text: no facts, and
        # LOC 0 — a UTF-16 file used to report twice its real line count here
        # (`errors="ignore"` turned its NULs into dropped bytes, not dropped
        # lines).
        return {"signatures": [], "docstrings": {}, "loc": 0}
    if rel.endswith(".py"):
        facts = _py_facts(src)
    elif rel.endswith(CANDIDATE_EXTS):
        facts = _js_facts(src)
    # a file the engine has no parser for: still drafted, facts empty
    else:
        facts = {"signatures": [], "docstrings": {}}
    facts["loc"] = len(src.splitlines())
    facts["signatures"] = facts["signatures"][:40]
    return facts


# `foo_test.cc`, `foo_unittest.cc`, `foo_tests.cpp` test `foo`; a CamelCase
# `FooTest.cpp` tests `Foo` only when it includes a test framework, because in
# embedded code `RamTest.c` is often the production RAM self-test.
_TEST_STEM_SUFFIXES = ("_unittest", "_tests", "_test")
_CAMEL_TEST_SUFFIXES = ("Tests", "Test")


def _tested_stem(rel, code_root=None):  # implements: REQ-CANDIDATES-1141
    """The stem of the code `rel` tests, or None when it is not a test."""
    stem = os.path.splitext(os.path.basename(rel))[0]
    if stem.startswith("test_"):
        return stem[len("test_"):]
    for suf in _TEST_STEM_SUFFIXES:
        if stem.endswith(suf) and len(stem) > len(suf):
            return stem[:-len(suf)]
    for suf in _CAMEL_TEST_SUFFIXES:
        if (stem.endswith(suf) and len(stem) > len(suf) and code_root
                and _is_test_path(rel, os.path.join(code_root, rel))):
            return stem[:-len(suf)]
    return None


# ---------- the pyramid names `init` would mint ----------
# One layer below the writer: draft.py imports candidates.py, never the other
# way round. Naming only: nothing below writes a file.

# implements: ARCH-EXTRACT-008  # implements: REQ-EXTRACT-981
SYS_PLACEHOLDER_ID = "SYS-NEEDS-A-NAME-001"


def _arch_slug(rel_dir):
    # implements: ARCH-EXTRACT-008  # implements: REQ-EXTRACT-981
    """Last two path segments — the spec's grouping key, not a unique id."""
    parts = [p for p in rel_dir.replace(os.sep, "/").split("/")
            if p not in ("", ".")]
    stem = "-".join(parts[-2:]) if parts else "ROOT"
    return re.sub(r"[^A-Za-z0-9]+", "-", stem).strip("-").upper() or "ROOT"


def _held_dirs(reqs, members):  # implements: REQ-EXTRACT-981
    """`{id: directories of the code under it}`, or None for an id held in a file
    not named after it: writing `<id>.md` would duplicate it, not reuse the file."""
    held = {rid: set() if os.path.basename(r.get("path") or "") == rid + ".md" else None
            for rid, r in reqs.items()}
    for rid, r in reqs.items():
        for up in _as_list(r["meta"].get("satisfies")):
            if held.get(up) is not None:
                held[up].update(os.path.dirname(m[1]) for m in members.get(rid, ()))
    return held


def _drafted_parents(reqs, members):  # implements: REQ-EXTRACT-981
    """`{directory: the architecture requirements its earlier drafts satisfy}`, whatever
    their ids. A draft is what still carries the rung `init` wrote: a hand-written
    requirement says nothing about the directory its code happens to be in."""
    out = {}
    for rid, r in reqs.items():
        meta, src = r["meta"], _drafted_from(r)
        if meta.get("level_source") != "auto" or meta.get("status") == "deprecated":
            continue
        ups = [u for u in _as_list(meta.get("satisfies")) if u in reqs
               and reqs[u]["meta"].get("level") == "architecture"
               and reqs[u]["meta"].get("status") != "deprecated"]
        files = {m[1] for m in members.get(rid, ()) if m[0] != "tested-by"}
        for f in files or ({src} if src else ()):
            out.setdefault(os.path.dirname(f), set()).update(ups)
    return out


def _assign_arch_ids(rel_dirs, ws):  # implements: REQ-EXTRACT-981
    """The architecture requirement each source directory's new drafts satisfy.

    The one its earlier drafts satisfy, so a parent the author renamed, moved or
    merged keeps its directory. Otherwise a unique id made from the directory.

    The directory is the only structural signal a per-file draft has, and
    it is a weak one: on this repo it would name capabilities `scripts`
    and `app/src/lib`, which are not capabilities. That is why the node it
    produces is a `draft` carrying `level_source: auto` — a proposal to
    rename, not a claim.

    The slug is still the last two path segments (REQ-EXTRACT-981). Two
    directories that share that slug (`src/lib` and `app/src/lib`) must
    not collapse onto one node — the second takes `-002`, `-003`, … so the
    pyramid keeps one ARCH row per directory. An id an earlier run gave to
    another directory of that slug (`held`) is not this one's either."""
    rel_dirs, held = set(rel_dirs), _held_dirs(ws.reqs, ws.members)
    parents = _drafted_parents(ws.reqs, ws.members)
    out = {d: next(iter(parents[d])) for d in rel_dirs if len(parents.get(d, ())) == 1}
    claimed = {rid for rid, dirs in held.items() if dirs is None} | set(out.values())
    for rel_dir in sorted(rel_dirs - set(out)):
        slug = _arch_slug(rel_dir)
        n = 1
        while True:
            aid = "ARCH-{}-{:03d}".format(slug, n)
            dirs = held.get(aid) or ()
            if aid not in claimed and (
                    rel_dir in dirs or slug not in map(_arch_slug, dirs)):
                out[rel_dir] = aid
                claimed.add(aid)
                break
            n += 1
        ups = sorted(parents.get(rel_dir, ()))
        if ups:
            print("note: the drafts of `{}` are under {} architecture requirements ({}{}). A new "
                  "one goes under {}: to move it, edit its `satisfies:`.".format(
                      rel_dir or ".", len(ups), ", ".join(ups[:3]),
                      ", ..." * (len(ups) > 3), aid), file=sys.stderr)
    return out


def _draft_id(rel):
    # implements: ARCH-EXTRACT-008  # implements: REQ-EXTRACT-850
    """Mint a draft capability id from a file's relative path. Path-aware so
    same-basename files in different dirs don't collide; falls back to FILE when
    the name has no usable A-Z0-9 token (e.g. `_.py`, non-ASCII stems)."""
    slug = re.sub(r"[^A-Z0-9]+", "-",
                 os.path.splitext(rel)[0].upper()).strip("-")
    return "DRAFT-" + (slug or "FILE")


def _drafted_from(r):  # implements: REQ-EXTRACT-850
    """The source requirement `r` still says it was drafted from, or None: a source
    `init` could not tag holds its id by that line alone."""
    said = re.search(r"(?m)^> DRAFT extracted from (.+?)(?:\. Describes| \(prose)", r["body"])
    return said and said.group(1)


def _pending_drafts(ws):  # implements: REQ-EXTRACT-850
    # implements: REQ-CANDIDATES-1222
    """`([(path, relative path, draft id)], test files left alone, C files with no function
    left alone)`: what `init` drafts, in the order it writes."""
    tagged, tests, bare, out = tagged_files(ws.members), 0, 0, []
    # an id another file's tag carries is taken, by an earlier run or by hand
    used = {cap for cap, ms in ws.members.items() if any(m[0] != "tested-by" for m in ms)}
    for fp, rel in _walk_files(
            ws.code_root, ws.reqs_dir,
            lambda fn, _r: _is_code_file(fn) or fn.endswith(PROSE_EXTS)):
        if rel in tagged or (cfg.REQUIREMENT_SOURCES and _requirement_source(fp)):
            continue                     # a requirement is not untagged code
        if untaggable_by_design(rel) or (
                fp.endswith(PROSE_EXTS) and classify_prose(rel) != "capability"):
            continue                     # bucket 1/2 -> never auto-drafted
        if _is_test_path(rel, fp):
            tests += 1
            continue
        if only_declares(fp):
            bare += 1
            continue
        cap = base = _draft_id(rel)
        k = 2
        while cap in used or (cap in ws.reqs                       # `a.py`, `a.js`
                              and _drafted_from(ws.reqs[cap]) not in (None, rel)):
            cap = "{}-{}".format(base, k); k += 1
        used.add(cap)
        if cap not in ws.reqs and not os.path.exists(os.path.join(ws.reqs_dir, cap + ".md")):
            out.append((fp, rel, cap))
    return out, tests, bare
