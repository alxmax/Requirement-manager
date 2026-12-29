"""The design review's limits. A repository changes one by naming it in
`requirements/_config.json`, where the requirement engine used to read them."""
# implements: REQ-DESIGN-952
import json
import os

DESIGN_PARAMS_MAX = 7           # encapsulation: a longer parameter list
DESIGN_CLUMP_MIN = 3            # encapsulation: parameters travelling together
DESIGN_CLUMP_FUNCS = 3          # ... through this many functions
DESIGN_FUNC_MAX_LINES = 80      # abstraction: a longer function
DESIGN_NESTING_MAX = 5          # abstraction: deeper nested blocks
DESIGN_PREFIX_GROUP = 6         # abstraction: top-level functions sharing a prefix
DESIGN_SHARED_METHODS = 3       # inheritance: unrelated classes sharing method names
DESIGN_ISINSTANCE_CHAIN = 3     # polymorphism: type tests on one name in one chain
DESIGN_BRANCH_CHAIN = 4         # polymorphism: `x == literal` branches on one name
DESIGN_FILE_MAX_LINES = 750     # standards: a longer source file
DESIGN_FILE_SPLIT_LINES = 1000  # standards: ... and past this, split it
DESIGN_LINE_MAX = 120           # standards: a wider line

NAMES = tuple(n for n in dir() if n.startswith("DESIGN_"))


def apply(values):
    """Set each limit `values` names. Returns the keys it could not use."""
    bad = []
    for key in sorted(values):
        if key in NAMES and type(values[key]) is int and values[key] > 0:
            globals()[key] = values[key]
        elif key in NAMES:
            bad.append(key)
    return bad


def load(root):
    """Apply `requirements/_config.json` under `root`; a missing or broken file changes nothing."""
    try:
        with open(os.path.join(root, "requirements", "_config.json"),
                  encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    return apply(data) if isinstance(data, dict) else []
