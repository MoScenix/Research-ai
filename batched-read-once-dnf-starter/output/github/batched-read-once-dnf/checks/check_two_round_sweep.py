"""Cross-check a heap implementation of the exact two-round formula."""

from fractions import Fraction
from heapq import heapify, heappop, heappush
from random import Random
from time import perf_counter

from check_batched_bellman import partitions, prefix_two_round_optimum


def depth_threshold(width, depth):
    return Fraction(1 << depth, width - depth + 2)


def minimizing_depth(width, failure):
    depth = 0
    while depth + 1 < width and depth_threshold(width, depth + 1) < failure:
        depth += 1
    return depth


def suffix_weight(width, depth):
    return Fraction(width - depth, 1 << depth)


def sweep_optimum(widths):
    """Return the optimal cost and depths in nondecreasing width order."""
    widths = tuple(sorted(widths))
    failure = Fraction(1)
    depths = [minimizing_depth(width, failure) for width in widths]
    queue = [
        (-depth_threshold(width, depth), index)
        for index, (width, depth) in enumerate(zip(widths, depths))
        if depth > 0
    ]
    heapify(queue)

    prefix_cost = 0
    suffix_cost = sum(depths)
    suffix_expected = sum(
        suffix_weight(width, depth) for width, depth in zip(widths, depths)
    )
    best_cost = suffix_cost + suffix_expected
    best_prefix = 0
    best_failure = failure

    for prefix, width in enumerate(widths, start=1):
        depth = depths[prefix - 1]
        prefix_cost += width
        suffix_cost -= depth
        suffix_expected -= suffix_weight(width, depth)
        failure *= 1 - Fraction(1, 1 << width)

        while queue:
            negative_key, index = queue[0]
            if index < prefix:
                heappop(queue)
                continue
            if -negative_key < failure:
                break
            heappop(queue)
            old_depth = depths[index]
            new_depth = old_depth - 1
            current_width = widths[index]
            suffix_cost -= 1
            suffix_expected += (
                suffix_weight(current_width, new_depth)
                - suffix_weight(current_width, old_depth)
            )
            depths[index] = new_depth
            if new_depth > 0:
                heappush(queue, (-depth_threshold(current_width, new_depth), index))

        cost = prefix_cost + suffix_cost + failure * suffix_expected
        if cost < best_cost:
            best_cost = cost
            best_prefix = prefix
            best_failure = failure

    best_depths = widths[:best_prefix] + tuple(
        minimizing_depth(width, best_failure) for width in widths[best_prefix:]
    )
    return best_cost, best_depths


def check(widths):
    exact_cost, exact_depths = prefix_two_round_optimum(widths)
    sweep_cost, sweep_depths = sweep_optimum(widths)
    assert (sweep_cost, sweep_depths) == (exact_cost, exact_depths), widths


def main():
    start = perf_counter()
    exhaustive = 0
    for total in range(1, 21):
        for widths in partitions(total):
            check(widths)
            exhaustive += 1

    equal_width = 0
    for width in (1, 2, 3, 4, 8, 16, 32):
        for count in (1, 2, 3, 5, 10, 20):
            check((width,) * count)
            equal_width += 1

    random = Random(20261213)
    for _ in range(200):
        check(tuple(random.randint(1, 50) for _ in range(random.randint(1, 20))))

    print(
        f"Verified exact cost and tie-broken batch on {exhaustive} partitions "
        f"through n=20, {equal_width} equal-width cases, and 200 seeded "
        f"mixed cases in {perf_counter() - start:.3f} s."
    )


if __name__ == "__main__":
    main()
