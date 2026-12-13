#!/usr/bin/env python3
"""Verify exact batched-DNF optimization over sorted residual-width partitions."""

import argparse
from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import product
import platform
from time import perf_counter

from check_batched_bellman import DecisionTree, partitions, show


def ordered_allocations(widths, minimum=0):
    """Enumerate nondecreasing residual widths with coordinate bounds."""
    if not widths:
        yield ()
        return
    for remaining in range(minimum, widths[0] + 1):
        for suffix in ordered_allocations(widths[1:], remaining):
            yield (remaining,) + suffix


def survival_count_distribution(probabilities):
    """Convolve independent Bernoulli trials into a count distribution."""
    distribution = [Fraction(1)]
    for probability in probabilities:
        following = [Fraction(0)] * (len(distribution) + 1)
        for count, mass in enumerate(distribution):
            following[count] += (1 - probability) * mass
            following[count + 1] += probability * mass
        distribution = following
    return distribution


@cache
def grouped_successors(widths, residual):
    """Return probabilities of residual partitions, omitting a known True."""
    no_true = Fraction(1)
    survival_by_width = defaultdict(list)
    for width, remaining in zip(widths, residual):
        chance = Fraction(1, 1 << (width - remaining))
        if remaining == 0:
            no_true *= 1 - chance
        else:
            survival_by_width[remaining].append(chance)

    group_outcomes = []
    for width, chances in sorted(survival_by_width.items()):
        distribution = survival_count_distribution(chances)
        group_outcomes.append(
            [
                ((width,) * count, probability)
                for count, probability in enumerate(distribution)
                if probability
            ]
        )

    outcomes = {}
    for choice in product(*group_outcomes):
        next_widths = ()
        probability = no_true
        for widths_in_group, group_probability in choice:
            next_widths += widths_in_group
            probability *= group_probability
        outcomes[next_widths] = probability
    return outcomes


def exhaustive_bit_successors(widths, residual):
    """Enumerate every bit answer in the proposed batch as a reference."""
    masks = []
    offset = 0
    for width, remaining in zip(widths, residual):
        queried = width - remaining
        masks.append(((1 << queried) - 1) << offset)
        offset += queried

    counts = defaultdict(int)
    for assignment in range(1 << offset):
        alive = []
        for mask, remaining in zip(masks, residual):
            if assignment & mask == mask:
                if remaining == 0:
                    break
                alive.append(remaining)
        else:
            counts[tuple(sorted(alive))] += 1
    return {
        next_widths: Fraction(count, 1 << offset)
        for next_widths, count in counts.items()
    }


def continuation_cost(successors, rounds):
    return sum(
        probability * partition_optimum(next_widths, rounds)[0]
        for next_widths, probability in successors.items()
    )


@cache
def partition_optimum(widths, rounds):
    """Compute the optimum and one ordered residual allocation."""
    if not widths:
        return Fraction(0), ()
    assert rounds >= 1
    total = sum(widths)
    best = Fraction(total)
    best_action = (0,) * len(widths)
    if rounds == 1:
        return best, best_action
    for residual in ordered_allocations(widths):
        cost = total - sum(residual)
        if not 0 < cost < best:
            continue
        cost += continuation_cost(grouped_successors(widths, residual), rounds - 1)
        if cost < best:
            best, best_action = cost, residual
    return best, best_action


def check_inversions(widths, allocation, successors):
    """Compare the continuation costs before and after every adjacent inversion."""
    comparisons = 0
    for index, (left, right) in enumerate(zip(allocation, allocation[1:])):
        if left <= right:
            continue
        swapped = allocation[:index] + (right, left) + allocation[index + 2 :]
        swapped_successors = grouped_successors(widths, swapped)
        for rounds in range(1, max(2, sum(allocation) + 1)):
            original_cost = continuation_cost(successors, rounds)
            swapped_cost = continuation_cost(swapped_successors, rounds)
            assert swapped_cost <= original_cost, (widths, allocation, swapped, rounds)
            comparisons += 1
    return comparisons


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-variables", type=int, default=8)
    args = parser.parse_args()
    if args.max_variables < 1:
        parser.error("the variable bound must be positive")

    start = perf_counter()
    formulas, optima, distributions, swaps = 0, 0, 0, 0
    print(f"Python {platform.python_version()} on {platform.system()} {platform.machine()}")
    print("n\twidths\tOPT_1_through_OPT_n\tfirst_residuals_for_2_rounds")
    for total in range(1, args.max_variables + 1):
        for widths in partitions(total):
            tree = DecisionTree(widths)
            values = []
            for rounds in range(1, total + 1):
                exact, _ = partition_optimum(widths, rounds)
                unrestricted = tree.batched(0, 0, rounds)
                assert exact == unrestricted, (widths, rounds, exact, unrestricted)
                values.append(exact)
                optima += 1
            _, first = partition_optimum(widths, 2)
            tree.clear_caches()
            observed_ordered = set()
            for allocation in product(*(range(width + 1) for width in widths)):
                if all(a <= b for a, b in zip(allocation, allocation[1:])):
                    observed_ordered.add(allocation)
                successors = grouped_successors(widths, allocation)
                assert successors == exhaustive_bit_successors(widths, allocation), (
                    widths,
                    allocation,
                )
                distributions += 1
                swaps += check_inversions(widths, allocation, successors)
            assert set(ordered_allocations(widths)) == observed_ordered, widths
            formulas += 1
            print(f"{total}\t{show(widths)}\t{','.join(map(str, values))}\t{show(first)}")
    print(
        f"Verified {formulas} formulas, {optima} exact optima, "
        f"{distributions} action distributions and {swaps} adjacent-inversion "
        f"comparisons in {perf_counter() - start:.3f} s."
    )


if __name__ == "__main__":
    main()
