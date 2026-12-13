"""Exact solver parameterized by missing rounds, and independent cross-checks."""

from collections import Counter
from fractions import Fraction
from math import comb
from time import perf_counter

from check_batched_bellman import partitions, sequential_in_width_order
from check_residual_partition_dp import (
    continuation_cost,
    exhaustive_bit_successors,
    partition_optimum,
)
from check_two_round_sweep import sweep_optimum


def excess_upper(long_terms, deficit):
    """Scaled upper bound from serial testing up to the last available round."""
    total = 0
    for skipped in range(deficit):
        ways = (comb(long_terms + skipped - 1, skipped)
                if long_terms else int(skipped == 0))
        left = deficit - skipped
        total += (1 << skipped) * ways * (1 if left == 1 else left << left)
    return total


def near_serial(widths, rounds, stats=None):
    """Return exact value and first depths in increasing width order.

    Rows are suffixes of the serial order. Only a small residual instance
    can require the partition solver. No recursion on the input length.
    """
    widths = tuple(sorted(widths))
    if not widths or widths[0] <= 0 or rounds <= 0:
        raise ValueError("positive widths and rounds required")
    n = sum(widths)
    first = (1,) + (0,) * (len(widths) - 1)
    if rounds == 1:
        return Fraction(n), widths
    if rounds == 2:
        return sweep_optimum(widths)
    seq = sequential_in_width_order(widths)
    k = n - rounds
    if k <= 0:
        return seq, first

    # At this size, the active first term is the last w bits before the
    # untouched suffix. Size - w identifies that suffix uniquely.
    layout = [None]
    for i in reversed(range(len(widths))):
        layout.extend((i, w) for w in range(1, widths[i] + 1))
    if stats is None:
        stats = Counter()
    values = {}
    stack = [(n, k)]
    while stack:
        size, missing = stack[-1]
        i, w = layout[size]
        budget = size - missing
        if missing == 1:
            # At size two the only batch must contain both bits.
            scaled = 1
            stats["one missing"] += 1
        elif budget == 1:
            state = (w,) + widths[i + 1:]
            scaled = (size - sequential_in_width_order(state)) * (1 << (size - 1))
            stats["last batch"] += 1
        else:
            regular = (size - 1, missing)
            early = (size - w, missing - w + 1)
            extra = w > 1 and early[1] > 0
            if regular not in values:
                stack.append(regular)
                continue
            if extra and early not in values:
                stack.append(early)
                continue
            scaled = values[regular]
            if extra:
                scaled += values[early] << (w - 1)
            exponent = w if i + 1 < len(widths) else 1
            if scaled <= 1 << (size - 1 - exponent):
                stats["certified singleton"] += 1
            else:
                # A competing batch can matter only inside the small tail.
                assert size < 12 * (missing + 1)
                state = (w,) + widths[i + 1:]
                if budget == 2:
                    optimum, depths = sweep_optimum(state)
                else:
                    optimum, residual = partition_optimum(state, budget)
                    depths = tuple(a - b for a, b in zip(state, residual))
                scaled = (optimum - sequential_in_width_order(state)) * (1 << (size - 1))
                if size == n:
                    first = depths
                stats["tail search"] += 1
                stats["largest tail"] = max(stats["largest tail"], size)
        assert scaled > 0 and int(scaled) == scaled
        values[size, missing] = int(scaled)
        stack.pop()
    return seq + Fraction(values[n, k], 1 << (n - 1)), first


def main():
    if not __debug__:
        raise RuntimeError("Checks require assertions.")
    start = perf_counter()
    stats = Counter()
    formulas = endpoints = comparisons = actions = 0
    for n in range(2, 13):
        for widths in partitions(n):
            formulas += 1
            seq = sequential_in_width_order(widths)
            assert seq >= 2 - Fraction(2, 1 << n)
            long_terms = sum(w >= 2 for w in widths)
            for k in range(1, n):
                cost, _ = partition_optimum(widths, n - k)
                exact, depths = near_serial(widths, n - k, stats)
                assert cost == exact, (widths, k, cost, exact)
                assert len(depths) == len(widths)
                assert all(0 <= a <= w for a, w in zip(depths, widths))
                # Replay every answer to the reported first batch. Tied
                # optima may use different batches in the two solvers.
                if n - k == 1:
                    assert depths == widths
                else:
                    residual = tuple(w - a for w, a in zip(widths, depths))
                    distribution = exhaustive_bit_successors(widths, residual)
                    assert sum(depths) + continuation_cost(distribution, n - k - 1) == cost
                actions += 1
                scaled = (cost - seq) * (1 << (n - 1))
                assert 0 < scaled <= excess_upper(long_terms, k)
                if k == 1:
                    assert scaled == 1
                    endpoints += 1
                comparisons += 1
    # The gap can depend on the widths once two rounds are missing.
    def gap(widths, k):
        n = sum(widths)
        return (near_serial(widths, n - k)[0]
                - sequential_in_width_order(widths)) * (1 << (n - 1))

    assert gap((4,), 2) == 5 and gap((2, 2), 2) == 3
    assert gap((2, 2, 2), 3) == 17
    assert stats["tail search"] and stats["certified singleton"]
    print(f"n=2..12: {formulas} partitions, {comparisons} comparisons with partition DP")
    print(f"n-1 exact increments: {endpoints}")
    print(f"first batch replays: {actions}")
    print("internal states:", dict(sorted(stats.items())))
    for size, k in [(256, 4), (1024, 6), (4096, 8)]:
        widths = (2,) * (size // 2)
        trace = Counter()
        value, _ = near_serial(widths, size - k, trace)
        scaled = (value - sequential_in_width_order(widths)) * (1 << (size - 1))
        lower = (1 << (k - 1)) * comb(len(widths) - 12 * (k + 1), k - 1)
        assert lower <= scaled <= excess_upper(len(widths), k)
        print(f"n={size}, k={k}, scaled gap={scaled}, largest tail={trace['largest tail']}")
    print(f"Verified in {perf_counter() - start:.3f} s.")


if __name__ == "__main__":
    main()
