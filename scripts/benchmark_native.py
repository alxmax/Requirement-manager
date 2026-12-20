"""Measure both engines against the same checkout and check command parity."""
# implements: ARCH-SELFGATE-039
import argparse
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1] / "plugin-full"
CASES = (("gate", "--full"), ("ask", "--dupes"), ("ask", "--search", "drift"),
         ("ask", "--design"))


def run(args, backend):
    env = dict(os.environ, REQMAP_BACKEND=backend, PYTHONHASHSEED="0")
    started = time.perf_counter()
    result = subprocess.run([sys.executable, "-X", "utf8", "scripts/reqmap.py",
                             *args, "--code", ".."], env=env, cwd=ROOT,
                            capture_output=True, check=True)
    return time.perf_counter() - started, result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=5)
    n = parser.parse_args().runs
    if n < 1:
        parser.error("--runs must be positive")
    print("command             Python(s)    Rust(s)   speedup", flush=True)
    for args in CASES:
        samples = {"python": [], "rust": []}
        for i in range(n):
            pair = {}
            for backend in (list(samples) if i % 2 == 0 else list(reversed(samples))):
                elapsed, pair[backend] = run(args, backend)
                samples[backend].append(elapsed)
            if pair["python"] != pair["rust"]:
                raise SystemExit("output mismatch for " + " ".join(args))
        py, rs = (statistics.median(v) for v in samples.values())
        print(f"{' '.join(args):20} {py:9.3f} {rs:9.3f} {py/rs:8.2f}x", flush=True)


if __name__ == "__main__":
    main()
