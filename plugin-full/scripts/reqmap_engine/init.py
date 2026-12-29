"""`init`: scaffold requirements/, seed .reqmapignore, draft, lock and map."""
import os

from . import ENGINE_DIR
from .draft import cmd_extract
from .gate import cmd_check
from .git import _git
from .mapcmd import cmd_map
from .parse import load_requirements
from .tags import _findall_tags
from .workspace import Workspace


def _reqmapignore_seed(code_root, reqs_dir):
    # implements: ARCH-INIT-012  # implements: REQ-INIT-860
    """Content for a freshly-seeded `.reqmapignore`. Normally ignores the
    vendored engine at `scripts/reqmap.py` — its `implements:` self-tags
    would otherwise read as dangling refs in a consumer repo. EXCEPTION —
    a self-hosting repo: when that file carries membership tags that
    resolve to requirements already present, the engine IS the managed
    code and must stay scanned, so the line is omitted (a comment
    explains why) to avoid orphaning those requirements."""
    header = ("# Paths reqmap should not scan (one fnmatch glob per "
              "line, # comments ok).\n"
              "# The bundled single-file viewer is a generated "
              "artifact, never a member.\n"
              "scripts/_map_viewer.html\n"
              "# Isolated agent worktrees. Each holds a FULL second "
              "copy of this repo, so a\n"
              "# local scan counts every member twice and reads the "
              "copies' tags as dangling\n"
              "# refs — errors that do not exist in the code, in "
              "files CI never checks out.\n"
              "# Both spellings: Claude Code creates "
              "`.claude/worktrees/`, older\n"
              "# parallel-session tooling `.worktrees/`.\n"
              ".worktrees/**\n"
              ".claude/worktrees/**\n"
              "# The plan, not a capability. `_read_roadmap` opens "
              "it by name, so the\n"
              "# scanner never needs to: left scanned, the extractor "
              "reads it as untagged\n"
              "# prose and drafts a requirement whose subject is the "
              "plan file itself.\n"
              "ROADMAP.md\n"
              "# The release history and the release workflow: read "
              "by name, or run\n"
              "# by CI, and neither is a capability to draft.\n"
              "CHANGELOG.md\n"
              ".github/workflows/reqmap-release.yml\n")
    engine = os.path.join(code_root, "scripts", "reqmap.py")
    req_ids = set(load_requirements(reqs_dir))
    if req_ids and os.path.isfile(engine):
        try:
            with open(engine, encoding="utf-8", errors="replace") as f:
                # expand comma-lists like scan_members
                tagged = {cap for (_role, cap) in _findall_tags(f.read())}
        except OSError:
            tagged = set()
        # self-hosting: the engine's tags point at local reqs
        if tagged & req_ids:
            return (header +
                    "# scripts/reqmap.py is intentionally NOT ignored: "
                    "this repo hosts its own\n"
                    "# requirements there (its membership tags resolve "
                    "to local requirements), so\n"
                    "# the engine must stay scanned. Add other "
                    "vendored/generated paths below.\n")
    return (header +
            "# The engine carries its own `implements:` self-tags; "
            "ignore it so the\n"
            "# gate does not flag them as dangling refs.\n"
            "scripts/reqmap.py\n"
            "scripts/reqmap_engine/**\n")


def _ignore_generated_map(code_root, reqs_dir):
    # implements: ARCH-INIT-012  # implements: REQ-INIT-860
    # implements: REQ-MAPUNTRACKED-1175
    """Add the map files to `.gitignore`, once. Every `sync` rebuilds them
    (ADR-0034, ADR-0111), so a committed copy only rewrites itself and
    conflicts on every parallel branch. A file git already tracks is left
    out: that repository chose to commit it. Appends; never rewrites a
    line already there. Returns the entries it added."""
    entries = [os.path.relpath(os.path.join(reqs_dir, name),
                               code_root).replace(os.sep, "/")
               for name in ("_map.html", "_map.json", "_map.md")
               if _git(["ls-files", "--error-unmatch", "--", name],
                       cwd=reqs_dir) is None]
    if not entries:
        return []
    path = os.path.join(code_root, ".gitignore")
    text = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8", errors="surrogateescape") as f:
            text = f.read()
    if "\0" in text or text.startswith(("\udcff\udcfe", "\udcfe\udcff")):
        print("note: .gitignore is UTF-16, left as it is - add "
              + ", ".join(entries))
        return []
    there = {ln.strip().lstrip("/") for ln in text.splitlines()}
    entries = [entry for entry in entries if entry not in there]
    if not entries:
        return []
    with open(path, "a", encoding="utf-8") as f:
        f.write(("\n" if text and not text.endswith("\n") else "")
                + "# Rebuilt by every reqmap sync; never committed.\n"
                + "\n".join(entries) + "\n")
    return entries


# What a person pastes into the file their assistant reads. `<ID>` keeps each
# line from reading as a tag wherever it is pasted.
ASSISTANT_BLOCK = (
    "Before you finish, run `python {e} gate` and fix every error.",
    "Before changing a requirement's code, read it: `python {e} gate --show <ID>`.",
    "Tag code with an `implements: <ID>` comment, and its test with `tested-by: <ID>`.",
    "Never set `status: confirmed`: a person confirms a requirement.",
)


def _print_assistant_block(code_root):
    # implements: ARCH-INIT-012  # implements: REQ-INIT-1132
    """The instructions for an assistant that does not load the skill, such
    as Copilot's chat: printed, never written, since that file is the
    repository's own (ADR-0084). The engine path is the one this repository
    runs; one outside it is named bare, as it cannot be committed."""
    try:
        rel = os.path.relpath(os.path.join(ENGINE_DIR, "reqmap.py"), code_root)
    except ValueError:          # Windows: another drive has no relative form
        rel = ".."
    engine = "reqmap.py" if rel.startswith("..") else rel.replace(os.sep, "/")
    print("\nFor Copilot or another assistant, paste into "
          ".github/copilot-instructions.md or AGENTS.md:")
    for line in ASSISTANT_BLOCK:
        print("  - " + line.format(e=engine))


def cmd_init(reqs_dir, code_root):
    # implements: ARCH-INIT-012  # implements: REQ-INIT-861
    """Set up a repository: create requirements/, seed a `.reqmapignore`
    (never over an existing one), draft requirements from the code no
    requirement claims, build the lock and the map, then print the next
    step. It has one form (ADR-0124): a plan, a release workflow, an MCP
    config or a site page is added when someone asks for it."""
    created = []
    if not os.path.isdir(reqs_dir):
        os.makedirs(reqs_dir, exist_ok=True)
        created.append(
            os.path.relpath(reqs_dir, code_root).replace(os.sep, "/")
            + "/")
    ignore = os.path.join(code_root, ".reqmapignore")
    if not os.path.exists(ignore):
        with open(ignore, "w", encoding="utf-8") as f:
            f.write(_reqmapignore_seed(code_root, reqs_dir))
        created.append(".reqmapignore")
    if _ignore_generated_map(code_root, reqs_dir):
        created.append(".gitignore entries for the map")
    print("Bootstrapping draft requirements from existing code...\n")
    # `load` reads the REQUIREMENT_SOURCES files too: none is drafted, all are locked
    cmd_extract(Workspace.load(reqs_dir, code_root))
    # extract wrote new files -> reload before locking + mapping
    ws = Workspace.load(reqs_dir, code_root)
    reqs = ws.reqs
    cmd_check(ws, update_lock=True)
    cmd_map(ws, code_root)
    print("\n" + "=" * 60)
    if not reqs:   # nothing to extract — don't masquerade as "all clean"
        print("reqmap initialized, but no requirements were extracted")
        print("(no supported source files found, or all are ignored "
              "by .reqmapignore).")
        if created:
            print("created: " + ", ".join(created))
        print("\nNext: write your first requirement as "
              "requirements/AREA-NAME-NNN.md.")
        return 0
    print("reqmap initialized — {} requirement(s) tracked.".format(len(reqs)))
    if created:
        print("created: " + ", ".join(created))
    print("\nNext: run `reqmap.py gate --risk` — it shows what to do, "
          "most important first.")
    print("Then wire the gate: add `python scripts/reqmap.py gate` to "
          "your pre-commit hook.")
    _print_assistant_block(code_root)
    # `init` drafts the three rungs only for code it EXTRACTED, and it
    # extracts only untagged files (ARCH-EXTRACT-008). On a repo that
    # already carries membership tags it therefore proposes nothing
    # and says so — which reads as "nothing to do" when the truth is
    # "this run could not reach your existing requirements".
    # `clarify --levels` is the path that can (ADR-0031); naming it
    # here is the difference between a gap a reader can close and one
    # they never learn about.
    _unlevelled = sum(1 for r in reqs.values() if not r["meta"].get("level"))
    if _unlevelled:
        print("\nNote: {} of {} requirement(s) declare no `level:`. "
              "`init` proposes rungs "
              "only for code it extracted, and it skips files that "
              "already carry a tag, so "
              "it cannot reach those.".format(_unlevelled, len(reqs)))
        print("Run `reqmap.py clarify --levels` to see a proposed "
              "rung for each "
              "(read-only; --apply writes them, marked "
              "`level_source: auto`).")
    return 0
