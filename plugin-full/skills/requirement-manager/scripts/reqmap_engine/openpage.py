"""`sync --open`: the review page, served to this computer only, so that a
person's yes on it is written by the engine.

A page opened as a file cannot start a program. Served from here it can ask for
two things and no more: move one requirement between `draft` and `confirmed`,
for the text the reader was shown, and rebuild the map.
"""
import json
import os
import secrets
import subprocess
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

from . import ENGINE_DIR
from .author import _write_frontmatter_status
from .evidence import text_hash
from .parse import load_requirements

PORT = 8791               # the first free one from here; a fixed start keeps
PORTS = 20                # what the browser remembers for the page
MAX_BODY = 1 << 16
MOVES = (("draft", "confirmed"), ("confirmed", "draft"))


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
    """One page and two requests. A request has to name this address, which a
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
        with open(self.server.page, "rb") as f:
            html = f.read()
        mark = '<head><script>window.__REQMAP_SERVER__="{}"</script>'.format(self.server.token)
        return self._send(200, html.replace(b"<head>", mark.encode("ascii"), 1), "text/html")

    def do_POST(self):
        given = self.headers.get("X-Reqmap-Token") or ""
        size = int(self.headers.get("Content-Length") or 0)
        if not self._here() or size > MAX_BODY or not secrets.compare_digest(
                given.encode("utf-8"), self.server.token.encode("ascii")):
            return self._send(403, {"why": "Refused."})
        try:
            asked = json.loads(self.rfile.read(size) or b"{}")
            if self.path == "/status":
                return self._send(200, self.server.status(asked))
            if self.path == "/sync":
                return self._send(200, {"ok": self.server.rebuild()})
        except (KeyError, TypeError, ValueError, OSError) as e:
            return self._send(400, {"why": str(e)})
        return self._send(404, {"why": "Not here."})


class PageServer(HTTPServer):  # implements: REQ-OPENPAGE-1191
    """Bound to 127.0.0.1. `pending` holds what was moved since the last map."""
    # on Windows this option lets another program take the port over
    allow_reuse_address = os.name != "nt"

    def __init__(self, reqs_dir, code_root, port=PORT):
        super().__init__(("127.0.0.1", port), _Page)
        self.reqs_dir, self.code_root = reqs_dir, code_root
        self.page = os.path.join(reqs_dir, "_map.html")
        self.token, self.pending = secrets.token_urlsafe(24), set()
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
    if server.pending:
        server.rebuild()
    return 0
