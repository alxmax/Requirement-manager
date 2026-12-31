"""Python tests that never run, for `vacuoustests`: read only when a tagged test
sits in a Python file. A skip that depends on the platform or on a version is
not one: the test runs somewhere.
"""
# implements: REQ-TESTGAPS-1146
import ast


def _dotted(node):
    """`pytest.mark.skip` as that text, for a name or an attribute chain."""
    if isinstance(node, ast.Attribute):
        return _dotted(node.value) + "." + node.attr
    return getattr(node, "id", "")


def _skips(node):  # implements: REQ-TESTGAPS-1146
    """True for a mark, decorator or call that skips whatever the platform:
    `skip`, or a conditional skip whose condition is a constant."""
    call = isinstance(node, ast.Call)
    name = _dotted(node.func if call else node).split(".")[-1]
    first = node.args[0] if call and node.args else None
    const = isinstance(first, ast.Constant) and not isinstance(first.value, str)
    return (name == "skip" or name in ("skipif", "skipIf") and const and bool(first.value)
            or name == "skipUnless" and const and not first.value)


def _marked(body):
    """True when a module or class body sets a `pytestmark` that skips."""
    for node in body:
        if isinstance(node, ast.Assign) and any(
                getattr(t, "id", "") == "pytestmark" for t in node.targets):
            marks = getattr(node.value, "elts", [node.value])
            if any(_skips(m) for m in marks):
                return True
    return False


def off_ranges(tree, nodes):  # implements: REQ-TESTGAPS-1146
    """[(first line, last line)] of what a class decorator or a `pytestmark`
    skips as a whole: the file, or a class."""
    if _marked(tree.body):
        return [(0, float("inf"))]
    return [(c.lineno, c.end_lineno) for c in nodes if isinstance(c, ast.ClassDef)
            and (any(_skips(d) for d in c.decorator_list) or _marked(c.body))]


def skipped(fn, off):  # implements: REQ-TESTGAPS-1146
    """True when the test never runs: its class or file is `off`, a decorator
    skips it, or its first statement does."""
    if any(_skips(d) for d in fn.decorator_list) \
            or any(lo <= fn.lineno <= hi for lo, hi in off):
        return True
    body = fn.body[1:] if ast.get_docstring(fn) is not None else fn.body
    first = body[0] if body else None
    if isinstance(first, ast.Raise) and first.exc is not None:
        exc = first.exc.func if isinstance(first.exc, ast.Call) else first.exc
        return _dotted(exc).split(".")[-1] == "SkipTest"
    return (isinstance(first, ast.Expr) and isinstance(first.value, ast.Call)
            and _dotted(first.value.func).split(".")[-1] in ("skip", "skipTest"))
