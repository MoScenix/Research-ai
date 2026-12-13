#!/usr/bin/env python3
"""Exact checks of the stopped-experiment argument in docs/rounds.md.

Use integer masks for transcripts, fractions for weights and prime-exponent
vectors for logarithms of rational numbers. No floating point log is used.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import accumulate
from platform import machine, python_version, system
from time import perf_counter

from check_batched_bellman import partitions


@cache
def factors(n):
    assert n > 0
    powers = Counter()
    p = 2
    while p * p <= n:
        while n % p == 0:
            powers[p] += 1
            n //= p
        p += 1
    if n != 1:
        powers[n] += 1
    return powers


def log_weight(vec, x, weight):
    """Add weight times ln(x) as a linear combination of ln(prime)."""
    if not weight:
        return
    assert x > 0
    for n, sign in ((x.numerator, 1), (x.denominator, -1)):
        for prime, exponent in factors(n).items():
            vec[prime] += weight * sign * exponent


@cache
def and_cost(w, h):
    if w == 0 or h == 1:
        return F(w)
    return min(a + and_cost(w - a, h - 1) / (1 << a) for a in range(w + 1))


def run(x, masks, n, style):
    """Two deterministic zero-error trees. The second can query dead terms."""
    seen, ones, history = 0, 0, []
    while True:
        live = [m for m in masks if not m & (seen ^ ones)]
        if not live or any((ones & m) == m for m in live):
            return tuple(history)
        available = ((1 << n) - 1 if style else sum(live)) & ~seen
        indices = [k for k in range(n) if available >> k & 1]
        shift = (ones + 2 * len(history) + style) % len(indices)
        order = indices[shift:] + indices[:shift]
        length = 1 + ((seen + ones.bit_count() + 2 * style) % 3)
        query = sum(1 << k for k in order[:length])
        history.append((query, x & query))
        seen |= query
        ones |= x & query


def stop(history, u, v, h):
    spent = 0
    start = None
    for i, (batch, _) in enumerate(history):
        after = spent + batch.bit_count()
        if start is None and after >= u:
            start = i
        if after >= v or (start is not None and i >= start + h):
            return (history[:i], batch.bit_count())
        spent = after
    return (history, 0)


def categories(x, masks):
    return min((m.bit_count() for m in masks if x & m == m), default=999)


def check(widths, style, metrics):
    n = sum(widths)
    masks = tuple(((1 << w) - 1) << (end - w)
                  for w, end in zip(widths, accumulate(widths)))
    space = range(1 << n)
    first_true = [categories(x, masks) for x in space]
    false = [x for x in space if first_true[x] == 999]
    trials = [run(x, masks, n, style) for x in space]
    for u, v, h in [(1, 2, 0), (1, 3, 1), (2, n + 1, 2),
                    (max(1, n // 2), n, 0), (2, n, 1), (1, n, 3)]:
        if u >= v:
            continue
        records = [stop(path, u, v, h) for path in trials]
        for x, history in enumerate(trials):
            totals = list(accumulate(b.bit_count() for b, _ in history))
            t = next((i for i, c in enumerate(totals) if c >= v), None)
            s = next((i for i, c in enumerate(totals) if c >= u), None)
            fast = t is not None and t - s <= h
            observed, plan = records[x]
            spend = sum(b.bit_count() for b, _ in observed)
            assert spend < v and fast == (spend + plan >= v)
            metrics["stopping decisions"] += 1
            if fast and t - s == h:
                metrics["fast at exact boundary"] += 1
        q_counts = Counter(records[x] for x in false)
        for j in range(1, max(widths) + 1):
            p_counts = Counter(records[x] for x in space if first_true[x] >= j)
            total_p = sum(p_counts.values())
            actual, projected = Counter(), Counter()
            for hist, count in q_counts.items():
                ratio = F(count * total_p, len(false) * p_counts[hist])
                log_weight(actual, ratio, F(count, len(false)))
                observed, _ = hist
                bits = sum(b for b, _ in observed)
                ones = sum(y for _, y in observed)
                product = F(1)
                for m, w in zip(masks, widths):
                    if w < j:
                        continue
                    s = (m & bits).bit_count()
                    live = (m & bits) == (m & ones)
                    product *= F((1 << w) - (int(live) << s), (1 << w) - 1)
                assert product == ratio
                metrics["cylinder likelihoods"] += 1

            chi = F(0)
            for m, w in zip(masks, widths):
                if w < j:
                    continue
                # One representative per assignment of the *other* terms.
                for others in (x for x in false if x & m == 0):
                    observed, _ = records[others | m]
                    prior, s, rounds, early = 0, 0, 0, None
                    for batch, _ in observed:
                        prior += batch.bit_count()
                        if batch & m:
                            if early is None:
                                early = prior < u
                            s += (batch & m).bit_count()
                            rounds += 1
                    if s == 0:
                        continue
                    den = (1 << w) - 1
                    weight = F(den, len(false))
                    survive = F((1 << (w - s)) - 1, den)
                    log_weight(projected, F((1 << w) - (1 << s), den), weight * survive)
                    log_weight(projected, F(1 << w, den), weight * (1 - survive))
                    local_chi = F((1 << s) - 1, den**2)
                    chi += weight * local_chi
                    metrics["fixed outside assignments with a touch"] += 1
                    if not early:
                        assert 1 <= rounds <= h
                        queried = sum((batch & m).bit_count() for x in false
                                      if x & ~m == others for batch, _ in records[x][0])
                        cost = F(queried, den)
                        assert 2 * cost >= and_cost(s, h)
                        assert local_chi * and_cost(w, h) <= 4 * cost / (1 << w)
                        metrics["late term cost bounds"] += 1
            assert actual == projected, (widths, style, u, v, h, j, actual, projected)
            cap = F(2 * u, 1 << j)
            if h:
                cap += F(4 * v, 1 << j) / and_cost(j, h)
            assert chi <= cap
            metrics["symbolic KL identities and rational bounds"] += 1


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all checks execute.")
    print(f"Python {python_version()} on {system()} {machine()}")
    start = perf_counter()
    metrics = Counter()
    for n in range(1, 9):
        for widths in partitions(n):
            metrics["partitions"] += 1
            for style in (0, 1):
                check(widths, style, metrics)
    for name in sorted(metrics):
        print(f"{name}: {metrics[name]}")
    # Every first answer is zero. A pointwise constant lower bound fails
    # without the good-event restriction. Use j = w, N = j * 2^j terms.
    for j in (4, 8, 12):
        half = 1 << (j - 1)
        ratio = F(2 * half - 1, 2 * half) ** (j * 2 * half)
        assert ratio < F(1, 2**j)
        print(f"all first answers zero: j={j}, P/Q < 2^(-{j})")
    print(f"Verified in {perf_counter() - start:.3f} s.")


if __name__ == "__main__":
    main()
