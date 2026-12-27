"""The drawing beside a requirement: `requirements/diagrams/<ID>.svg`, made on
the page `sync --open` serves. It illustrates; what was agreed is the text."""
import hashlib
import os
import re
from xml.etree import ElementTree

from .evidence import text_hash
from .parse import load_requirements

FOLDER = "diagrams"
MAX_SHOWN = 1 << 19       # a larger file is named by `sync`, not put in the page
_SVG = "{http://www.w3.org/2000/svg}"
_TAGS = {_SVG + t for t in ("svg", "metadata", "style", "g", "rect", "path", "text")}
_ATTRS = {"viewBox", "width", "height", "x", "y", "rx", "d", "class", "fill", "stroke",
          "stroke-width"}
_ACTIVE_RE = re.compile(r"url\s*\(|@import|\\|javascript:", re.I)
_TEXT_RE = re.compile(r'(<svg\b[^>]*?) data-text="([0-9a-f]*)"')


def may_have(r):  # implements: REQ-DIAGRAM-1209
    """A code-rung requirement is a few rules; a drawing shows how parts meet."""
    return r["meta"].get("level") != "code"


def _place(reqs_dir, rid):  # implements: REQ-DIAGRAM-1209
    """The one path of `rid`, or None for an id that is no plain file name."""
    plain = re.fullmatch(r"[A-Za-z0-9][\w.-]*", rid)
    return os.path.join(reqs_dir, FOLDER, rid + ".svg") if plain else None


def _bytes(path):  # implements: REQ-DIAGRAM-1209
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return b""


def _sha(data):  # implements: REQ-DIAGRAM-1209
    return hashlib.sha256(data).hexdigest()[:16] if data else ""


def unsafe(svg):  # implements: REQ-DIAGRAM-1210
    """Why `svg` is not a drawing of this page, or "". Lists what may be in one,
    so that a script, a handler or a link has no way in under another name."""
    if "<!" in svg or "<?" in svg:
        return "it holds a declaration"
    try:
        root = ElementTree.fromstring(svg)
    except (ElementTree.ParseError, ValueError) as e:
        return "it is no SVG ({})".format(e)
    for el in root.iter():
        if el.tag not in _TAGS or (el is root) != (el.tag == _SVG + "svg"):
            return "it holds <{}>".format(el.tag.split("}")[-1])
        for name, value in el.items():
            if name not in _ATTRS or _ACTIVE_RE.search(value):
                return "it holds the attribute {}".format(name)
        if el.tag == _SVG + "style" and _ACTIVE_RE.search(el.text or ""):
            return "its style loads something"
    return ""


def save(reqs_dir, asked):  # implements: REQ-DIAGRAM-1209  # implements: REQ-DIAGRAM-1210
    """`{"hash"}` of the drawing now in the file ("" once an empty one took the
    file away), or `{"why"}` nothing was written."""
    rid, svg = asked["id"], asked["svg"]
    r = load_requirements(reqs_dir).get(rid)
    path = _place(reqs_dir, rid) if r else None
    if not path or not may_have(r):
        return {"why": "This requirement cannot have a diagram."}
    if text_hash(r["body"]) != asked["text"]:
        return {"why": "Its text changed after this page was built. Run sync and read it again."}
    if _sha(_bytes(path)) != asked["was"]:
        return {"why": "The diagram's file changed after this page read it. Load the page again."}
    if not svg:
        if asked["was"]:
            os.remove(path)
        return {"hash": ""}
    why = unsafe(svg)
    if why:
        return {"why": "The diagram was refused: {}.".format(why)}
    data = svg.replace("<svg", '<svg data-text="{}"'.format(asked["text"]), 1).encode("utf-8")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)
    return {"hash": _sha(data)}


def read_all(reqs_dir, reqs):  # implements: REQ-DIAGRAM-1211
    """`({id: {"svg", "hash", "old"}}, [problem])`: `old` when the requirement's
    text is no longer the one the drawing was saved with."""
    out, problems = {}, []
    folder = os.path.join(reqs_dir, FOLDER)
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
        rid, ext = os.path.splitext(name)
        if ext != ".svg":
            continue
        data = _bytes(os.path.join(folder, name))
        r = reqs.get(rid)
        why = ("no requirement has this id" if not r else
               "a `level: code` requirement shows no diagram" if not may_have(r) else
               "larger than {} KB".format(MAX_SHOWN >> 10) if len(data) > MAX_SHOWN else "")
        if why:
            problems.append("{}/{}: {}".format(FOLDER, name, why))
            continue
        svg = data.decode("utf-8", "replace")
        held = _TEXT_RE.search(svg)
        out[rid] = {"svg": svg, "hash": _sha(data),
                    "old": bool(held) and held.group(2) != text_hash(r["body"])}
    return out, problems
