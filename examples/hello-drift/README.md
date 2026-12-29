# hello-drift

One requirement, one file, one contract change: the smallest thing `gate` can catch.

`requirements/HELLO-GREET-001.md` asked from the start for the spaces around `name` to be
stripped — names arrive from forms with stray spaces — and `hello.py` does exactly that:
`greet(" Ada ")` returns `Hello, Ada!`. A person read it, set `status: confirmed`, and
`sync` recorded the contract in `requirements/_reqlock.json`. At that point the gate was
green.

Then the contract gained one more rule: an empty `name` greets `Hello, there!`. The code
that backs it, `hello.py`, was not touched.

Run the gate from this directory:

```
$ python ../../plugin-full/scripts/reqmap.py gate
WARN  RM018 HELLO-GREET-001: DRIFT — contract changed since lock; re-check 1 member(s): hello.py:1

1 requirements (1 confirmed, 0 legacy-schema), 1 members, 0 errors, 1 warnings.
...
gate: PASS — link sync + drift + test links, readability, map freshness; 1 confirmed, 0 draft (text not enforced) (2 advice: `gate --risk`).
```

The spec moved ahead of the code, and the gate names the file to re-check. Drift is a
warning (`DRIFT_SEVERITY: "error"` in
`requirements/_config.json` makes it an error). To accept it, make `hello.py` match the new clause
and run `python ../../plugin-full/scripts/reqmap.py sync --accept-drift "why"`. To see it again
from scratch, `git checkout .` in this directory.

In your own repository, the engine sits at `scripts/reqmap.py` and the commands drop the
`../../plugin-full/` prefix.
