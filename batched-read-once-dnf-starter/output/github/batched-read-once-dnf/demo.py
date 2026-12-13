#!/usr/bin/env python3
"""Exact expected cost and first batch for disjoint ANDs on fair bits."""

import argparse
from fractions import Fraction
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))

from check_batched_bellman import sequential_in_width_order
from check_near_serial import near_serial
from check_two_round_sweep import sweep_optimum


def solve(widths, rounds):
    """Return one optimal batch. Depths correspond to sorted widths."""
    widths = tuple(sorted(widths))
    if not widths or widths[0] <= 0 or rounds <= 0:
        raise ValueError("positive widths and rounds required")
    if rounds == 1:
        return Fraction(sum(widths)), widths
    if rounds == 2:
        return sweep_optimum(widths)
    return near_serial(widths, rounds)


def show(values):
    return "(" + ", ".join(map(str, values)) + ")"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("widths", type=int, nargs="+", help="positive AND widths")
    parser.add_argument("--rounds", type=int, default=2, metavar="R",
                        help="maximum rounds (default 2)")
    parser.add_argument("--table", action="store_true",
                        help="show rounds 1 through R (intended for small instances)")
    args = parser.parse_args()
    widths = tuple(sorted(args.widths))
    if widths[0] < 1 or args.rounds < 1:
        parser.error("widths and rounds must be positive integers")
    n = sum(widths)
    # Exact fractions can have more than the interpreter's decimal print limit.
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    seq = sequential_in_width_order(widths)
    print(f"widths = {show(widths)}    n = {n}")
    print(f"sequential = {seq}")
    print("rounds    cost    cost / sequential    first depths")
    budgets = range(1, min(args.rounds, n) + 1) if args.table else [args.rounds]
    for r in budgets:
        cost, depths = solve(widths, r)
        print(f"{r:>6}    {str(cost):>6}    {str(cost / seq):>17}    {show(depths)}")


if __name__ == "__main__":
    main()
