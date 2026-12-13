"""Exactly check finite one-term observation distributions."""

from collections import Counter
from fractions import Fraction

checked = 0
for width in range(1, 13):
    worlds = 1 << width
    q = Fraction(1, worlds)
    for queried in range(width + 1):
        mask = (1 << queried) - 1
        unconditioned = Counter(world & mask for world in range(worlds))
        conditioned = Counter(world & mask for world in range(worlds - 1))
        chi_squared = 0
        variation = 0
        for answer, count in unconditioned.items():
            p = Fraction(count, worlds)
            p_false = Fraction(conditioned[answer], worlds - 1)
            chi_squared += (p_false - p) ** 2 / p
            variation += abs(p_false - p) / 2
        assert chi_squared == q ** 2 * ((1 << queried) - 1) / (1 - q) ** 2
        assert chi_squared <= 4 * q * queried / width
        assert 4 * variation ** 2 <= chi_squared
        checked += 1
print(f"Verified {checked} cases using exact rational arithmetic.")
