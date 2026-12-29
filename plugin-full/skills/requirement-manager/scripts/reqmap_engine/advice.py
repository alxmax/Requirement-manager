"""The Advice bucket of `gate --risk`: what `gate` counts and does not print."""
# implements: REQ-NEXT-1220
import contextlib
import io

from .gate import GateMode, cmd_check
from .lint import cmd_lint
from .model import GateResult


def advice_lines(ws, show_all, top_n):
    """The bucket's lines, or [] for none. One line per check, the most frequent
    first, each with its first finding; `show_all` prints every finding. The
    gate's own stages collect it, so the count is the one `gate` prints."""
    result, void = GateResult(), io.StringIO()
    with contextlib.redirect_stdout(void), contextlib.redirect_stderr(void):
        cmd_check(ws, False, mode=GateMode(False, None, True), findings=result)
        cmd_lint(ws, strict=True, quiet=True, findings=result)
    if not result.advice:
        return []
    checks = {}
    for f in result.advice:
        checks.setdefault(f["rule"], []).append(f)
    ranked = sorted(checks.items(), key=lambda c: (-len(c[1]), c[0]))
    out = ["Advice ({})".format(len(result.advice))]
    for rule, found in ranked if show_all else ranked[:top_n]:
        out.append("  {} ({})".format(rule, len(found)))
        for f in found if show_all else found[:1]:
            text = str(f) if (f["rid"] or "") in str(f) else "{}: {}".format(f["rid"], f)
            out.append("    " + (text if show_all or len(text) <= 90
                                 else text[:87] + "..."))
    if not show_all:
        out.append("  every finding: `reqmap.py gate --risk --all`")
    return out + ["  -> Nothing here is broken. Fix what helps; `gate_exempt:` and "
                  "`lint_exempt:` silence a check for one requirement.\n"]
