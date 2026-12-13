"""Verify one-sided symbolic thresholds on the two distance compressions."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from functools import total_ordering
from pathlib import Path
from random import Random
from runpy import run_path

base = run_path(str(Path(__file__).with_name("check-compression.py")))
Edge, INF = base['Edge'], base['INF']


def affine_type(decide, strict, ledger):
    @total_ordering
    @dataclass(frozen=True)
    class Affine:
        a: F
        slope: F

        def __add__(self, other):
            if other == INF:
                return INF
            if isinstance(other, Affine):
                return Affine(self.a + other.a, self.slope + other.slope)
            return Affine(self.a + other, self.slope)

        __radd__ = __add__

        def __sub__(self, other):
            return Affine(self.a-other.a, self.slope-other.slope)

        def __lt__(self, other):
            if other == INF:
                return True
            if not isinstance(other, Affine):
                other = Affine(other, 0)
            a = self.a-other.a
            b = self.slope-other.slope
            if b == 0:
                return a < 0
            z = -a / b
            if z < 0:
                left = False
            elif z > 1:
                left = True
            else:
                left = decide(z, strict)
                ledger['oracle calls'] += 1
            return b > 0 if left else b < 0

    return Affine


def audit(edges, n, bags, parents, totals):
    paths = list(base['all_simple_paths'](edges, n, 0, n-1))
    p = min(paths, key=lambda route: sum(edges[e].weight for e in route))
    gaps = []
    for q in paths:
        if q == p:
            continue
        a = base['minimum_gap'](edges, p, q, 0)
        slope = base['minimum_gap'](edges, p, q, 1)-a
        assert a >= 0 and slope <= 0
        gaps.append((a, slope))

    def decide(x, strict):
        return any((a + b*x < 0 if strict else a + b*x <= 0) for a, b in gaps)

    inst0 = base['split_with_portals'](edges, n, p, 0)
    inst1 = base['split_with_portals'](edges, n, p, 1)
    fixed0, variable0, starts, ends, by_vertex, ref0 = inst0
    fixed1, variable1, starts1, ends1, by1, ref1 = inst1
    assert (starts, ends, by_vertex) == (starts1, ends1, by1)
    for strict in (False, True):
        def active_at_one(a, b):
            return a+b < 0 if strict else a+b <= 0

        expected = min((-a/b if b else F(0) for a, b in gaps
                        if active_at_one(a, b)), default=INF)
        if not decide(1, strict):
            totals['infinite'] += 1
            assert expected == INF
            continue
        if not strict and decide(0, strict):
            totals['zero weak'] += 1
            assert expected == 0
            continue
        Affine = affine_type(decide, strict, totals)
        fixed = []
        for (u, v, w0), (x, y, w1) in zip(fixed0, fixed1, strict=True):
            assert (u,v) == (x,y)
            fixed.append((u, v, Affine(w0,w1-w0)))
        variables = []
        for f0, f1 in zip(variable0, variable1, strict=True):
            assert (f0.u, f0.v, f0.threshold) == (f1.u,f1.v,f1.threshold)
            w = Affine(f0.base,f1.base-f0.base)
            fee = Affine(f0.fee,f1.fee-f0.fee)
            variables.append(base['VariableEdge'](f0.u, f0.v, w, fee, f0.threshold))
        reference = Affine(ref0, ref1-ref0)
        for b in (1, min(3,len(starts)), len(starts)):
            cell_costs = base['audit_dense'](fixed,variables,starts,ends,b)
            result = min(cell_costs.values())-reference
            assert result.slope < 0 and -result.a / result.slope == expected
        cell_costs = base['audit_tree'](fixed,variables,starts,ends,bags,parents,by_vertex)
        result = min(cell_costs.values())-reference
        assert result.slope < 0 and -result.a / result.slope == expected
        totals['symbolic'] += 1
        totals['strict zero' if strict and expected == 0 else 'weak one' if expected == 1 else 'interior'] += 1


def main():
    rng = Random(481719)
    stats = Counter()
    for cyclic in (False,True):
        for _ in range(160):
            n = rng.randint(4,10)
            edges,bags,parents = base['make_graph'](rng, n, cyclic)
            audit(edges,n,bags,parents,stats)
    for weights in ((1,2,0),(1,1,0),(1,1,1),(1,2,1)):
        a,b,g = weights
        audit([Edge(0,1,F(a),0),Edge(0,1,F(b),g)],2,[{0,1}],[None],stats)
    audit([Edge(0,1,F(1),0),Edge(1,3,F(1),1),Edge(1,2,F(1),2),Edge(2,1,F(1),3)],
          4,[{0,1},{1,3},{1,2}],[None,0,0],stats)
    count = stats["symbolic"] + stats["infinite"] + stats["zero weak"]
    print(f"Exact radii: {count} weak/strict thresholds, {stats['symbolic']} symbolic runs")
    print(f"Symbolic runs: {stats['interior']} interior, {stats['weak one']} weak at one, "
          f"{stats['strict zero']} strict at zero, {stats['oracle calls']} affine comparisons")


if __name__ == '__main__':
    main()
