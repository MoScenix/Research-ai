#!/usr/bin/env python3
"""Run the exact regressions and optionally check the Lean proof sources."""

import argparse
from difflib import unified_diff
from pathlib import Path
import platform
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
CHECKS = ROOT / "checks"
PYTHON = [sys.executable, "-E", "-B"]


def run(command, expected=0):
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode != expected:
        raise SystemExit(f"Unexpected exit {result.returncode} from {command[0]}\n"
                         + result.stdout + result.stderr)
    return result.stdout.strip()


def normalized(output):
    lines = output.strip().splitlines()
    if lines and lines[0].startswith("Python "):
        lines.pop(0)
    return [re.sub(r" in [0-9.]+ s\.$", ".", line) for line in lines]


def compare(label, actual, expected):
    if actual != expected:
        raise SystemExit("\n".join(unified_diff(expected, actual,
                                                fromfile=label, tofile="run",
                                                lineterm="")))


def python_checks():
    print("Python", platform.python_version(), platform.system(), platform.machine())
    for script, baseline, options in [
        ("observations", None, []),
        ("stopped_transcripts", "stopped_transcript", []),
        ("two_round_sweep", None, []),
        ("batched_bellman", "two_round_frontier", ["--max-variables", "0",
                                                   "--frontier-max", "20"]),
        ("near_serial", "near_serial", []),
        ("batched_bellman", "batched_bellman", []),
        ("residual_partition_dp", "residual_partition", []),
    ]:
        output = run(PYTHON + [f"checks/check_{script}.py"] + options)
        if baseline:
            record = (CHECKS / f"{baseline}_results.txt").read_text(encoding="utf-8")
            compare(baseline, normalized(output), normalized(record))
        else:
            line = ("Verified 90 cases using exact rational arithmetic."
                    if script == "observations" else
                    "Verified exact cost and tie-broken batch on 2713 partitions "
                    "through n=20, 42 equal-width cases, and 200 seeded mixed cases.")
            compare(script, normalized(output), [line])
        print(baseline or script, output.splitlines()[-1], flush=True)


def demo_checks():
    table = run(PYTHON + ["demo.py", "4", "1", "3", "--rounds", "8", "--table"])
    rows = table.splitlines()
    compare("sequential", rows[1:2], ["sequential = 345/128"])
    compare("demo", [line.split()[1] for line in rows[3:]],
            ["8", "17/4", "13/4", "23/8", "179/64", "11/4", "173/64", "345/128"])
    compare("first batch", rows[4].split(), "2 17/4 544/345 (1, 0, 1)".split())
    for args, cost in [(["3"], "2"), (["1"], "1"),
                       (["1", "1", "--rounds", "9"], "3/2")]:
        result = run(PYTHON + ["demo.py"] + args)
        compare("single / saturated", [result.splitlines()[-1].split()[1]], [cost])
    for args in [[], ["0"], ["-1"], ["x"], ["1", "--rounds", "0"]]:
        run(PYTHON + ["demo.py"] + args, expected=2)
    print("Demo and argument checks passed.", flush=True)


def lean_checks(lean):
    version = run([lean, "--version"])
    if not re.search(r"version 4\.36\.0,", version):
        raise SystemExit(f"Need Lean 4.36.0, got {version}")
    print(version)
    dependency_lines = []
    for source in sorted((ROOT / "lean").glob("*.lean")):
        print(source.name, flush=True)
        output = run([lean, "-DwarningAsError=true", str(source.relative_to(ROOT))])
        if "sorryAx" in output:
            raise SystemExit(output)
        dependency_lines += output.splitlines()
    expected = (CHECKS / "axioms.txt").read_text(encoding="utf-8").splitlines()
    compare("axioms.txt", dependency_lines, expected)
    print(f"{len(dependency_lines)} axiom reports match.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", nargs="?", const="lean", metavar="EXECUTABLE",
                        help="also run Lean 4.36.0, optionally with the given executable")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        raise SystemExit("Use Python 3.10 or later.")
    if not __debug__:
        raise SystemExit("Verification requires Python assertions. Run without -O.")
    demo_checks()
    python_checks()
    if args.lean:
        lean_checks(args.lean)
    print("Requested checks passed.")


if __name__ == "__main__":
    main()
