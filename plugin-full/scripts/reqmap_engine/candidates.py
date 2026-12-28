"""`plan`: read-only capability-extraction plan from file facts (Python, JS,
Markdown)."""
import ast, json, os, re, sys

from . import MAP_ENGINE_VERSION, config as cfg
from .model import _as_list
from .orphans import _requirement_source
from .scan import _walk_files, read_source_text
from .tags import PROSE_EXTS, _is_code_file, _is_test_path, classify_prose, tagged_files


# ---------- candidates (capability extraction plan) ----------
# Stage 1 of AI extraction: gather the raw material an authoring step (a human
# or an LLM agent) needs to write a real, capability-level requirement.
# READ-ONLY — emits a JSON plan, writes NO .md, so it cannot repeat extract's
# empty-stub failure. Languages `plan` can read FACTS from (docstrings,
# signatures). Every scannable code file is a candidate regardless — three
# evidence runs (zlib: 0 candidates for 94 C files, gin: none for 99 Go files,
# awesome-compose: none for 35 Dockerfiles) showed a plan that silently omitted
# most of what `draft` then produced.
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
    """Module/symbol docstrings, top-level signatures and import targets via the
    stdlib `ast`. A SyntaxError/ValueError yields empty facts so one unparseable
    file (incl. a source with an embedded NUL byte, which ast.parse rejects with
    ValueError, not SyntaxError) never aborts the whole plan."""
    facts = {"signatures": [], "docstrings": {}, "imports": []}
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
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for n in node.names:
                imports.add(n.name.split(".")[0])
        elif (isinstance(node, ast.ImportFrom) and node.module
                and node.level == 0):
            imports.add(node.module.split(".")[0])
    facts["imports"] = sorted(imports)
    return facts


def _js_facts(src):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """Best-effort JS/TS facts via regex (no stdlib JS parser): the leading
    block comment as the module doc, and top-level function/binding names.
    Imports are not resolved for JS in v1 (the agent and _capmap.json fill
    that gap)."""
    facts = {"signatures": [], "docstrings": {}, "imports": []}
    # Leading block comment via plain string scan over a capped prefix — NOT a
    # regex. The old `/\*+(.*?)\*/` backtracks O(n^2) on a file opening with a
    # long run of `*` (a DoS on `candidates`); str.find is linear and cannot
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
        return {"signatures": [], "docstrings": {}, "imports": [], "loc": 0}
    if rel.endswith(".py"):
        facts = _py_facts(src)
    elif rel.endswith(CANDIDATE_EXTS):
        facts = _js_facts(src)
    # a candidate the engine has no parser for: still listed, facts empty
    else:
        facts = {"signatures": [], "docstrings": {}, "imports": []}
    facts["loc"] = len(src.splitlines())
    facts["signatures"] = facts["signatures"][:40]
    return facts


def _load_capmap(reqs_dir):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-827
    """Optional `requirements/_capmap.json`: a hand-authored capability
    grouping, authoritative when present. Shape: {"capabilities": [{id, layer,
    files:[...]}]} (a bare list is also accepted). Returns []; fail-open on
    absent/unreadable."""
    try:
        with open(os.path.join(reqs_dir, "_capmap.json"),
                  encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError):   # absent, not JSON, or not UTF-8
        return []
    caps = data.get("capabilities", []) if isinstance(data, dict) else data
    out = []
    if isinstance(caps, list):
        for c in caps:
            if isinstance(c, dict) and c.get("id") and c.get("files"):
                out.append({"id": c["id"], "layer": c.get("layer"),
                            "files": [f.replace(os.sep, "/")
                                      for f in _as_list(c["files"])]})
    return out


def _mint_cap_id(rel):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-827
    """A TAG_RE-valid suggested id from a path stem (Stage 2 may rename it)."""
    slug = re.sub(
        r"[^A-Z0-9]+", "-", os.path.splitext(rel)[0].upper()).strip("-")
    return (slug or "MOD") + "-001"


def _collect_files(code_root, reqs_dir):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """Sorted rel paths of candidate source files, honoring _prune_dirs (noise +
    the SSOT dir) and .reqmapignore — the same exclusions scan_members uses. No
    prose file is ever collected."""
    out = []
    for fp, rel in _walk_files(code_root, reqs_dir):
        fn = os.path.basename(fp)
        if _is_code_file(fn) and not fn.endswith(PROSE_EXTS):
            out.append(rel)
    return out


def _minted_groups(files, facts_by_file, reqs_dir, reqs):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """Grouping: _capmap.json wins; uncovered files fall back to one-per-file.

    De-duplicates minted ids: two files sharing a slug (foo.py + foo.js, or
    foo-bar + foo_bar) would otherwise mint the same id and conflate two
    distinct candidates downstream — bump the numeric suffix on collision.
    Seed from capmap groups AND existing requirement ids so a minted id never
    duplicates a real requirement either."""
    groups, claimed = [], set()
    for entry in _load_capmap(reqs_dir):
        present = [f for f in entry["files"] if f in facts_by_file]
        if present:
            groups.append({"id": entry["id"], "layer": entry.get("layer"),
                            "files": present})
            claimed.update(present)
    used_ids = {g["id"] for g in groups} | set(reqs)
    for rel in files:
        if rel in claimed:
            continue
        cid = _mint_cap_id(rel)
        if cid in used_ids:
            stem = cid[:-3]                 # _mint_cap_id always ends in "-001"
            n = 2
            while "{}{:03d}".format(stem, n) in used_ids:
                n += 1
            cid = "{}{:03d}".format(stem, n)
        used_ids.add(cid)
        groups.append({"id": cid, "layer": None, "files": [rel]})
    return groups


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


def _test_by_stem_index(files, code_root=None):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """Map each stem to the test files that test it, so the per-group
    tested_by lookup in `_build_candidates` is O(1) per stem instead of
    rescanning `files` per group."""
    test_by_stem = {}
    for r in files:
        stem = _tested_stem(r, code_root)
        if stem:
            test_by_stem.setdefault(stem, []).append(r)
    return test_by_stem


def _build_candidates(groups, facts_by_file, index, tagged, code_root=None):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """One candidate dict per group: signatures, docstrings, imports, deps,
    tested_by. `index` holds the three lookups: `stem_of` (a module name to
    its file), `group_of` (a file to its group id) and `test_by_stem`."""
    stem_of, group_id_of_file = index["stem_of"], index["group_of"]
    test_by_stem = index["test_by_stem"]
    cands = []
    for g in groups:
        sigs, docs, imps, loc = [], {}, set(), 0
        my_stems = set()
        for f in g["files"]:
            ff = facts_by_file[f]
            sigs += ["{}: {}".format(f, s) for s in ff["signatures"]]
            for k, v in ff["docstrings"].items():
                docs["{}:{}".format(f, k)] = v
            imps.update(ff["imports"])
            loc += ff.get("loc", 0)
            my_stems.add(os.path.splitext(os.path.basename(f))[0])
        own = set(g["files"])
        deps = sorted({group_id_of_file[stem_of[m]] for m in imps
                       if m in stem_of and stem_of[m] not in own})
        tested_by = sorted(
            t for stem in my_stems for t in test_by_stem.get(stem, ()))
        existing = next((tagged[f] for f in g["files"] if f in tagged), None)
        cands.append({  # implements: REQ-CANDIDATES-827
            "suggested_id": g["id"], "_layer": g["layer"], "files": g["files"],
            "docstrings": docs, "signatures": sigs[:60],
            "imports": sorted(imps),
            "depends_on": deps, "tested_by": tested_by, "loc": loc,
            "existing_req": existing,
            "split_candidate": loc > cfg.SPLIT_LOC_THRESHOLD,
            "is_test": bool(g["files"]) and all(
                _is_test_path(f, os.path.join(code_root, f)) if code_root
                else _is_test_path(f) for f in g["files"]),
        })
    return cands


def _annotate_fanin(cands):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-827
    """Mutate cands in place: importer_count and suggested_layer (bus vs
    feature), both derived from how many other candidates depend_on each one."""
    fanin = {}
    for c in cands:
        for d in c["depends_on"]:
            fanin[d] = fanin.get(d, 0) + 1
    for c in cands:
        n = fanin.get(c["suggested_id"], 0)
        c["importer_count"] = n
        # implements: REQ-CANDIDATES-827
        c["suggested_layer"] = (
            c.pop("_layer")
            or ("bus" if n >= cfg.BUS_FANIN_THRESHOLD else "feature")
        )


def _annotate_pyramid(cands, ws):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-PLANLEVEL-1006
    # implements: REQ-PLANDRAFTID-1010
    """Mutate cands in place with the rung and architecture parent `init` would
    mint, and return the upper rungs as `{"architecture": [...], "system": <id
    or None>}`.

    `init` writes three rungs (ADR-0036) and the plan reported none of them, so
    the only way to see the pyramid a run would produce was to let it write
    every file first. A candidate that is already linked in code is not drafted,
    so it gets no rung — stating one would describe a write that will not
    happen."""
    ids = {rel: cap for _fp, rel, cap in _pending_drafts(ws)[0]}
    id_of = _assign_arch_ids(map(os.path.dirname, ids), ws)
    for c in cands:
        first = None if c["existing_req"] else next((f for f in c["files"] if f in ids), None)
        c["level"] = "code" if first else None
        c["arch_id"] = id_of[os.path.dirname(first)] if first else None
        # DISCLOSURE, not unification (REQ-PLANDRAFTID-1010): `suggested_id`
        # is the group-level name an author may adopt, `draft_id` is the id
        # the write path will actually mint for this file. They differ on
        # purpose — `DRAFT-` is the marker that a requirement is an
        # unreviewed auto-draft — so the plan states both rather than
        # renaming either.
        c["draft_id"] = ids.get(first)
    arch = sorted(set(id_of.values()))
    # the apex is written only with an architecture rung to hang under it
    return {"architecture": arch,
            "system": SYS_PLACEHOLDER_ID if set(arch) - set(ws.reqs) else None}


def cmd_candidates(ws):
    # implements: ARCH-CANDIDATES-009  # implements: REQ-CANDIDATES-826
    """Emit a deterministic JSON capability-extraction plan and write NO .md.
    Grouping: authoritative `requirements/_capmap.json` when present, else one
    candidate per file (the Stage-2 agent merges/splits using judgment)."""
    reqs = ws.reqs
    members, reqs_dir, code_root = ws.members, ws.reqs_dir, ws.code_root
    files = _collect_files(code_root, reqs_dir)
    facts_by_file = {rel: _file_facts(os.path.join(code_root, rel), rel)
                     for rel in files}

    # file -> the requirement it is already linked to
    tagged = tagged_files(members)

    # depends_on is resolved by matching an import name to a file STEM. Known
    # limitation (Stage-1 heuristic): an import that shadows a stdlib/3rd-party
    # name (e.g. `import json` next to a local json.py) or collides with a
    # same-basename file in another dir can yield a false edge — the Stage-2
    # author prunes these.
    stem_of = {os.path.splitext(os.path.basename(r))[0]: r
              for r in files}  # for depends_on

    groups = _minted_groups(files, facts_by_file, reqs_dir, reqs)
    group_id_of_file = {f: g["id"] for g in groups for f in g["files"]}
    test_by_stem = _test_by_stem_index(files, code_root)
    index = {"stem_of": stem_of, "group_of": group_id_of_file,
             "test_by_stem": test_by_stem}
    cands = _build_candidates(groups, facts_by_file, index, tagged, code_root)
    _annotate_fanin(cands)
    pyramid = _annotate_pyramid(cands, ws)

    authored = sum(1 for c in cands if c["existing_req"])
    plan = {
        "engine_version": MAP_ENGINE_VERSION,
        # the three rungs `init` would write, before it writes them
        # (REQ-PLANLEVEL-1006)
        "pyramid": pyramid,
        # surfaces the unfilled-plan gap so an advisory plan nobody authored
        # cannot masquerade as coverage (with_existing_req = candidates
        # already tagged in code)
        "coverage_summary": {"total_candidates": len(cands),
                             "with_existing_req": authored},
        "lineage_note": ("A generated-from/implements tag records "
                         "authoring lineage only; it "
                         "does NOT mean the requirement auto-tracks later "
                         "edits to the source "
                         "file. Re-touch the requirement's "
                         "Contract+Acceptance when the source's "
                         "behavior changes."),
        "bus": sorted(c["suggested_id"] for c in cands
                     if c["suggested_layer"] == "bus"),
        "candidates": cands,
    }
    print(json.dumps(plan, indent=2, ensure_ascii=False))
    return 0


# ---------- the pyramid names `init` would mint ----------
# These live HERE, one layer below the writer, because `--plan` must be
# able to say what `init` will write without importing it (draft.py
# imports candidates.py, never the other way round). Naming only: nothing
# below writes a file.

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
    # implements: REQ-PLANDRAFTID-1010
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


def _pending_drafts(ws):  # implements: REQ-EXTRACT-850  # implements: REQ-PLANDRAFTID-1010
    """`([(path, relative path, draft id)], test files left alone)`: what `init` drafts, in
    the order it writes. The plan reads the same list, so it names the same ids."""
    # the same definition `plan` reports (REQ-PLANTAGGED-1005)
    tagged, tests, out = tagged_files(ws.members), 0, []
    # an id another file's tag carries is taken, by an earlier run or by hand
    used = {cap for cap, ms in ws.members.items() if any(m[0] != "tested-by" for m in ms)}
    for fp, rel in _walk_files(
            ws.code_root, ws.reqs_dir,
            lambda fn, _r: _is_code_file(fn) or fn.endswith(PROSE_EXTS)):
        if rel in tagged or (cfg.REQUIREMENT_SOURCES and _requirement_source(fp)):
            continue                     # a requirement is not untagged code
        if fp.endswith(PROSE_EXTS) and classify_prose(rel) != "capability":
            continue                     # bucket 1/2 -> never auto-drafted
        if _is_test_path(rel, fp):
            tests += 1
            continue
        cap = base = _draft_id(rel)
        k = 2
        while cap in used or (cap in ws.reqs                       # `a.py`, `a.js`
                              and _drafted_from(ws.reqs[cap]) not in (None, rel)):
            cap = "{}-{}".format(base, k); k += 1
        used.add(cap)
        if cap not in ws.reqs and not os.path.exists(os.path.join(ws.reqs_dir, cap + ".md")):
            out.append((fp, rel, cap))
    return out, tests
