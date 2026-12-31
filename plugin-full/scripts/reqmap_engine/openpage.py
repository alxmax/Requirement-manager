"""`sync --open`: the review page, served to this computer only, so that a
person's yes on it is written by the engine.

A page opened as a file cannot start a program. Served from here it can ask for
four things and no more: move one requirement between `draft` and `confirmed`,
for the text the reader was shown, put answers under open questions or take one
back, save a requirement's diagram, and rebuild the map.
"""
import fnmatch
import contextlib
import json
import os
import secrets
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import ENGINE_DIR
from .answers import print_waiting, write_answer
from .author import _write_frontmatter_status
from .diagrams import read_all, save
from .evidence import text_hash
from .git import _git, _git_root
from .parse import load_requirements
from .scan import load_ignore

PORT = 8791               # the first free one from here; a fixed start keeps
PORTS = 20                # what the browser remembers for the page
MAX_BODY = 1 << 16
MOVES = (("draft", "confirmed"), ("confirmed", "draft"))


def _code_root(reqs_dir, repo):  # implements: REQ-OPENPAGE-1193
    """The folder the code is scanned from. `_memberlock.json` names every
    member relative to it, so the folder those paths exist under is the one."""
    parent = os.path.dirname(reqs_dir)
    try:
        with open(os.path.join(reqs_dir, "_memberlock.json"), encoding="utf-8") as f:
            held = json.load(f)["members"].values()
        paths = {name.split("#")[0] for one in held for name in one}
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return parent
    return max((parent, repo), key=lambda root: sum(
        os.path.exists(os.path.join(root, p)) for p in paths))


def _holds(folder):  # implements: REQ-OPENPAGE-1193
    """A lock, or on a first run a requirement: not any folder of the name."""
    return os.path.exists(os.path.join(folder, "_reqlock.json")) or bool(
        load_requirements(folder))


def find_repo(start="."):  # implements: REQ-OPENPAGE-1193
    """`(reqs_dir, code_root)` of the repository around `start`, or `(None, why)`.
    The nearest `requirements/` going up wins; else the only one git tracks
    below the top, one `.reqmapignore` there leaves out aside (an example, say);
    else the folder this engine is vendored in."""
    here = os.path.realpath(start)
    repo = os.path.realpath(_git_root(here))
    found, at = [], here
    while not found:
        near = [at] if os.path.basename(at) == "requirements" else []
        found = [d for d in near + [os.path.join(at, "requirements")]
                 if _holds(d)][:1]
        if at in (repo, os.path.dirname(at)):
            break
        at = os.path.dirname(at)
    if not found:
        listed = _git(["-C", repo, "ls-files", "-z", "--", "*_reqlock.json"]) or ""
        skip = load_ignore(repo)
        found = [os.path.normpath(os.path.join(repo, os.path.dirname(p)))
                 for p in listed.split("\0")
                 if p and not any(fnmatch.fnmatchcase(p, pat) for pat in skip)]
    if not found and _holds(ENGINE_DIR):
        found = [ENGINE_DIR]
        repo = os.path.realpath(_git_root(ENGINE_DIR))
    if len(found) == 1:
        reqs_dir = os.path.normpath(found[0])
        return reqs_dir, _code_root(reqs_dir, repo)
    if found:
        return None, "several here, name one with --reqs and --code: " + ", ".join(sorted(found))
    return None, "no requirements in {}. Run it inside the repository, or run `init`.".format(repo)


def move_status(reqs_dir, rid, shown, was, to):  # implements: REQ-OPENPAGE-1192
    """Write `to` as the status of `rid`. Returns "" when its file now says so,
    else why nothing was written: an answer holds only for the text shown."""
    if (was, to) not in MOVES:
        return "That status is not this page's to write."
    r = load_requirements(reqs_dir).get(rid)
    if not r:
        return "The file does not hold this requirement."
    now = r["meta"].get("status")
    if now == to:
        return ""
    if now != was:
        return "Its status is no longer the one on this page."
    if text_hash(r["body"]) != shown:
        return "Its text changed after this page was built. Run sync and read it again."
    return "" if _write_frontmatter_status(r, to) else "Its status line could not be changed."


class _Page(BaseHTTPRequestHandler):  # implements: REQ-OPENPAGE-1191
    """One page and four requests. A request has to name this address, which a
    page of another site that points its name here cannot, and carry the token
    only this page was given."""

    def log_message(self, *_args):
        pass

    def _send(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        self.send_response(code)
        for name, value in (("Content-Type", kind + "; charset=utf-8"),
                            ("Content-Length", str(len(data))),
                            ("Cache-Control", "no-store"), ("X-Frame-Options", "DENY")):
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def _here(self):
        return self.headers.get("Host") in self.server.names

    def do_GET(self):
        if not self._here() or self.path != "/":
            return self._send(404, {"why": "Not here."})
        try:
            with self.server.lock, open(self.server.page, "rb") as f:
                html = f.read()
                # as the files are now: one saved since the last map shows too
                now = json.dumps(self.server.diagrams()).replace("<", "\\u003c")
        except OSError as e:
            return self._send(404, {"why": str(e)})
        mark = ('<head><script>window.__REQMAP_SERVER__="{}";window.__REQMAP_DIAGRAMS__={}'
                '</script>').format(self.server.token, now)
        return self._send(200, html.replace(b"<head>", mark.encode("ascii"), 1), "text/html")

    def _refuse(self, code, why):
        """Answer, then read what is still being sent: closed before, the answer is lost."""
        self._send(code, {"why": why})
        self.connection.settimeout(0.5)
        with contextlib.suppress(OSError):
            any(not self.rfile.read1(MAX_BODY) for _ in range(64))     # up to 4 MB

    def do_POST(self):
        given = self.headers.get("X-Reqmap-Token") or ""
        size = self.headers.get("Content-Length") or "0"
        if not self._here() or not size.isdecimal() or int(size[:9]) > MAX_BODY \
                or not secrets.compare_digest(
                    given.encode("utf-8"), self.server.token.encode("ascii")):
            return self._refuse(403, "Refused.")
        act = {"/status": self.server.status, "/answer": self.server.answer,
               "/diagram": self.server.diagram,
               "/sync": lambda _asked: {"ok": self.server.rebuild()}}.get(self.path)
        if not act:
            return self._refuse(404, "Not here.")
        try:
            asked = json.loads(self.rfile.read(int(size)) or b"{}")
            with self.server.lock:
                out = act(asked)
        except (KeyError, TypeError, ValueError, OSError) as e:
            return self._send(400, {"why": str(e)})
        return self._send(200, out)


class PageServer(ThreadingHTTPServer):  # implements: REQ-OPENPAGE-1191
    """Bound to 127.0.0.1. `pending` holds what was moved since the last map.
    A thread for each connection, since a browser opens some it never uses and
    one of those would hold up every answer; `lock` keeps the work one at a time."""
    # on Windows this option lets another program take the port over
    allow_reuse_address = os.name != "nt"

    def __init__(self, reqs_dir, code_root, port=PORT):
        super().__init__(("127.0.0.1", port), _Page)
        self.reqs_dir, self.code_root = reqs_dir, code_root
        self.page = os.path.join(reqs_dir, "_map.html")
        self.token, self.pending = secrets.token_urlsafe(24), set()
        self.lock = threading.Lock()
        at = self.server_address[1]
        self.names = ("127.0.0.1:%d" % at, "localhost:%d" % at)
        self.url = "http://127.0.0.1:%d/" % at

    def status(self, asked):
        out = {"written": [], "refused": []}
        for item in asked["items"]:
            rid = item["id"]
            why = move_status(self.reqs_dir, rid, item["hash"], asked["from"], asked["to"])
            if why:
                out["refused"].append({"id": rid, "why": why})
                continue
            out["written"].append(rid)
            self.pending.add(rid)
            print("  {}  {} -> {}".format(rid, asked["from"], asked["to"]), flush=True)
        return out

    def answer(self, asked):  # implements: REQ-OPENPAGE-1194
        """For each of `items`, `{"line", "hash"}`: the line written or taken away,
        and the hash of the text now, when the page knew the text before; or
        `{"why"}`, which stops none of the others."""
        reqs, out = load_requirements(self.reqs_dir), []
        for item in asked["items"]:
            rid = item["id"]
            line, why = "", "The file does not hold this requirement."
            if rid in reqs:
                try:
                    line, why = write_answer(
                        reqs[rid], item["lines"], item.get("text"), item.get("line"))
                except (ValueError, OSError) as e:
                    why = str(e)
            out.append({"why": why} if why else {"line": line, "hash": item.get("hash")})
            if not why:
                self.pending.add(rid)
                print("  {}  answer {}".format(
                    rid, "taken back" if item.get("line") else "written"), flush=True)
        now = load_requirements(self.reqs_dir)
        for item, done in zip(asked["items"], out):
            rid = item["id"]
            if "line" in done and text_hash(reqs[rid]["body"]) == item.get("hash"):
                done["hash"] = text_hash(now[rid]["body"])
        return {"items": out}

    def diagrams(self):  # implements: REQ-DIAGRAM-1211
        return read_all(self.reqs_dir, load_requirements(self.reqs_dir))[0]

    def diagram(self, asked):  # implements: REQ-DIAGRAM-1210
        out = save(self.reqs_dir, asked)
        if "why" not in out:
            self.pending.add(asked["id"])
            print("  {}  diagram {}".format(
                asked["id"], "saved" if out["hash"] else "removed"), flush=True)
        return out

    def rebuild(self):
        """A `sync --evidence` of its own, so no state of this run leaks into
        the map. A failing gate still writes it (exit 1)."""
        print("  rebuilding the map ...", flush=True)
        rc = subprocess.call(
            [sys.executable, "-X", "utf8", os.path.join(ENGINE_DIR, "reqmap.py"), "sync",
             "--evidence", "--reqs", self.reqs_dir, "--code", self.code_root],
            stdout=subprocess.DEVNULL)
        if rc in (0, 1):
            self.pending.clear()
        return rc in (0, 1)


def open_page(reqs_dir, code_root, show=webbrowser.open):  # implements: ARCH-OPENPAGE-083
    """Serve the page until Ctrl+C, then bring the map up to date."""
    if not os.path.exists(os.path.join(reqs_dir, "_map.html")):
        print("sync --open: no page to show - the viewer template is not beside "
              "the engine", file=sys.stderr)
        return 1
    server = None
    for port in range(PORT, PORT + PORTS):
        try:
            server = PageServer(reqs_dir, code_root, port)
            break
        except OSError:
            continue
    if server is None:
        print("sync --open: ports {}-{} are all taken".format(PORT, PORT + PORTS - 1),
              file=sys.stderr)
        return 1
    print("\nReview at {}  - what you confirm there is written to the files.\n"
          "Ctrl+C when you are done.".format(server.url), flush=True)
    show(server.url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    server.server_close()
    with server.lock:       # an answer on its way is written first
        if server.pending:
            server.rebuild()
    print_waiting(load_requirements(reqs_dir))
    return 0
