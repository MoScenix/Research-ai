#!/usr/bin/env python3
"""Exact finite checks for zero-error batch evaluation of read-once DNF."""

import argparse
from fractions import Fraction
from functools import cache
import platform
from time import perf_counter


def partitions(total, minimum=1):
    """Yield nondecreasing positive widths with the given sum."""
    if total == 0:
        yield ()
        return
    for width in range(minimum, total + 1):
        for suffix in partitions(total - width, width):
            yield (width,) + suffix


def submasks(mask):
    """Yield every submask, including zero."""
    subset = mask
    while subset:
        yield subset
        subset = (subset - 1) & mask
    yield 0


class DecisionTree:
    def __init__(self, widths):
        self.full_mask = (1 << sum(widths)) - 1
        self.terms = []
        offset = 0
        for width in widths:
            self.terms.append(((1 << width) - 1) << offset)
            offset += width
        self.truth_table = tuple(
            any(assignment & term == term for term in self.terms)
            for assignment in range(self.full_mask + 1)
        )
        self.constant = cache(self._constant)
        self.batched = cache(self._batched)
        self.sequential = cache(self._sequential)

    def _constant(self, zeros, ones):
        if any(ones & term == term for term in self.terms):
            return True
        if all(zeros & term for term in self.terms):
            return False
        return None

    def _batched(self, zeros, ones, rounds, prefix_only=False):
        if self.constant(zeros, ones) is not None:
            return Fraction(0)
        if rounds == 0:
            return None

        unknown = self.full_mask ^ (zeros | ones)
        if prefix_only:
            live_terms = sorted(
                (term & unknown for term in self.terms if not (term & zeros)),
                key=int.bit_count,
            )
        best = None
        for batch in submasks(unknown):
            if not batch:
                continue
            size = batch.bit_count()
            if best is not None and size >= best:
                continue
            if prefix_only and not self.is_full_item_prefix(batch, live_terms):
                continue
            following_cost = Fraction(0)
            for answers in submasks(batch):
                cost = self.batched(
                    zeros | (batch ^ answers), ones | answers, rounds - 1, prefix_only
                )
                if cost is None:
                    break
                following_cost += cost
            else:
                expected_cost = size + following_cost / (1 << size)
                if best is None or expected_cost < best:
                    best = expected_cost
        return best

    @staticmethod
    def is_full_item_prefix(batch, live_terms):
        partial_encountered = False
        for term in live_terms:
            if batch & term == term:
                if partial_encountered:
                    return False
            else:
                partial_encountered = True
        return True

    def _sequential(self, zeros, ones):
        if self.constant(zeros, ones) is not None:
            return Fraction(0)
        unknown = self.full_mask ^ (zeros | ones)
        return min(
            1 + (self.sequential(zeros | bit, ones) + self.sequential(zeros, ones | bit)) / 2
            for bit in submasks(unknown)
            if bit.bit_count() == 1
        )

    def check_last_round(self):
        """Check necessity with pairs of complete assignments from the truth table."""
        states = 0
        for known in submasks(self.full_mask):
            unknown = self.full_mask ^ known
            for ones in submasks(known):
                zeros = known ^ ones
                completions = tuple(ones | subset for subset in submasks(unknown))
                values = {self.truth_table[assignment] for assignment in completions}
                constant_value = next(iter(values)) if len(values) == 1 else None
                assert self.constant(zeros, ones) == constant_value, (zeros, ones)

                required = 0
                for assignment in completions:
                    possible_flips = unknown ^ (assignment & unknown)
                    while possible_flips:
                        bit = possible_flips & -possible_flips
                        possible_flips ^= bit
                        if self.truth_table[assignment] != self.truth_table[assignment | bit]:
                            required |= bit

                predicted = 0
                if constant_value is None:
                    for term in self.terms:
                        if not (zeros & term):
                            predicted |= term & unknown
                assert predicted == required, (zeros, ones, predicted, required)

                # A batch is sufficient when projecting onto it never merges
                # completions with different function values.
                projected = {}
                for assignment in completions:
                    observation = assignment & required
                    truth = self.truth_table[assignment]
                    assert projected.setdefault(observation, truth) == truth
                assert self.batched(zeros, ones, 1) == required.bit_count()
                states += 1
        return states

    def clear_caches(self):
        self.constant.cache_clear()
        self.batched.cache_clear()
        self.sequential.cache_clear()


def best_partial_depth(width, failure_probability):
    """Minimize s + failure_probability * (width-s) * 2**(-s) over s < width."""
    low, high = 0, width - 1
    while low < high:
        depth = (low + high) // 2
        if failure_probability * (width - depth + 1) > (1 << (depth + 1)):
            low = depth + 1
        else:
            high = depth
    return low


def prefix_two_round_optimum(widths):
    """Compute the exact two-round optimum by the full-item prefix formula."""
    widths = tuple(sorted(widths))
    full_cost = 0
    failure_probability = Fraction(1)
    best = None
    best_depths = None
    for prefix in range(len(widths) + 1):
        cost = full_cost
        depths = list(widths[:prefix])
        for width in widths[prefix:]:
            depth = best_partial_depth(width, failure_probability)
            cost += depth + failure_probability * Fraction(width - depth, 1 << depth)
            depths.append(depth)
        if best is None or cost < best:
            best, best_depths = cost, tuple(depths)
        if prefix < len(widths):
            width = widths[prefix]
            full_cost += width
            failure_probability *= 1 - Fraction(1, 1 << width)
    return best, best_depths


def sequential_in_width_order(widths):
    """Expected cost of evaluating entire terms in nondecreasing width order."""
    survival = Fraction(1)
    cost = Fraction(0)
    for width in sorted(widths):
        term_failure = 1 - Fraction(1, 1 << width)
        cost += 2 * survival * term_failure
        survival *= term_failure
    return cost


def show(widths):
    return "+".join(map(str, widths))


def run_bellman(maximum, prefix_through):
    start = perf_counter()
    formulas, states, prefix_checks = 0, 0, 0
    print("n\twidths\tOPT_1\tOPT_2\tOPT_seq\tOPT_2/OPT_seq\tprefix_first_batch")
    for total in range(1, maximum + 1):
        for widths in partitions(total):
            tree = DecisionTree(widths)
            one = tree.batched(0, 0, 1)
            two = tree.batched(0, 0, 2)
            seq = tree.sequential(0, 0)
            prefix_cost, depths = prefix_two_round_optimum(widths)
            assert seq == sequential_in_width_order(widths), widths
            assert two == prefix_cost, widths
            assert 0 < seq <= two <= one == total, widths
            for rounds in range(1, min(total, prefix_through) + 1):
                assert tree.batched(0, 0, rounds) == tree.batched(0, 0, rounds, True), (
                    widths,
                    rounds,
                )
                prefix_checks += 1
            states += tree.check_last_round()
            formulas += 1
            tree.clear_caches()
            print(f"{total}\t{show(widths)}\t{one}\t{two}\t{seq}\t{two / seq}\t{show(depths)}")
    print(
        f"Verified {formulas} formulas, {states} partial assignments, and {prefix_checks} "
        f"restricted/unrestricted comparisons (through {prefix_through} rounds) "
        f"in {perf_counter() - start:.3f} s."
    )


def run_frontier(maximum):
    start = perf_counter()
    formulas = 0
    print("n\tmaximizing_widths\tmax_OPT_2/OPT_seq\tties")
    for total in range(1, maximum + 1):
        winners = []
        best = Fraction(0)
        for widths in partitions(total):
            two, _ = prefix_two_round_optimum(widths)
            ratio = two / sequential_in_width_order(widths)
            if ratio > best:
                best, winners = ratio, [widths]
            elif ratio == best:
                winners.append(widths)
            formulas += 1
        print(f"{total}\t{show(winners[0])}\t{best}\t{len(winners)}")
    print(f"Evaluated the prefix formula on {formulas} formulas in {perf_counter() - start:.3f} s.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-variables", type=int, default=8)
    parser.add_argument("--frontier-max", type=int, default=0)
    parser.add_argument("--check-prefix-through", type=int, default=4)
    args = parser.parse_args()
    if min(args.max_variables, args.frontier_max, args.check_prefix_through) < 0:
        parser.error("variable and round bounds must be nonnegative")
    print(f"Python {platform.python_version()} on {platform.system()} {platform.machine()}")
    if args.max_variables:
        run_bellman(args.max_variables, args.check_prefix_through)
    if args.frontier_max:
        run_frontier(args.frontier_max)


if __name__ == "__main__":
    main()
