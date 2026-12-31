"""Tests that report a failure through what they return, for `vacuoustests`: read only
for a test that asserts nothing which can fail.
"""
# implements: REQ-TESTGAPS-1146
import ast


def own_runner(tree):  # implements: REQ-TESTGAPS-1146
    """True when the file runs its tests itself, so it can read what they return.
    unittest and pytest do not: under them a returned False still passes."""
    calls = [n.func for n in ast.walk(tree) if isinstance(n, ast.Call)]
    return (any(isinstance(n, ast.If) and "__main__" in ast.dump(n.test) for n in tree.body)
            and not any(isinstance(f, ast.Attribute) and f.attr == "main"
                        and getattr(f.value, "id", "") in ("unittest", "pytest")
                        for f in calls))


def returns_a_result(fn):  # implements: REQ-TESTGAPS-1146
    """True when some `return` of `fn` can say that the test failed: its value, or
    the first item of its tuple, is not a constant that passes."""
    todo = list(fn.body)
    while todo:
        node = todo.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue                     # what an inner function returns is not the result
        todo.extend(ast.iter_child_nodes(node))
        value = node.value if isinstance(node, ast.Return) else None
        if isinstance(value, ast.Tuple) and value.elts:
            value = value.elts[0]
        if value is not None and not (isinstance(value, ast.Constant)
                                      and (value.value is None or value.value)):
            return True
    return False
