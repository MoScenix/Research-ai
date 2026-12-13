"""Compare both recursive distance compressions with direct exact distances."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import accumulate, product
from pathlib import Path
from random import Random
from runpy import run_path
from typing import NamedTuple


helpers = run_path(str(Path(__file__).with_name("check-span-ov.py")))
Edge = helpers["Edge"]
all_simple_paths = helpers["all_simple_paths"]
distance = helpers["distance"]
minimum_gap = helpers["minimum_gap"]
parameters = helpers["parameters"]
INF = float("inf")


class VariableEdge(NamedTuple):
    u: int
    v: int
    base: F
    fee: F
    threshold: int


def split_with_portals(edges, n, reference, radius):
    vertices, split_edges, kinds = parameters(edges, n, reference)
    prefix = list(accumulate((edges[e].weight for e in reference), initial=F(0)))
    marks = sorted(a for a, kind in kinds.values() if kind in ("start", "end", "both"))
    ranks = {position: rank for rank, position in enumerate(marks, 1)}
    blocks = list(accumulate((i in ranks for i in range(1, len(vertices))), initial=0))
    k = len(marks) + 1
    starts = tuple(range(2*n, 2*n+k))
    ends = tuple(range(2*n+k, 2*n+2*k))
    fixed, variable, by_vertex = [], [], {}
    for i, v in enumerate(vertices):
        s, t = starts[blocks[i]], ends[blocks[i]]
        fixed.extend(((s, v+n, (1+radius)*prefix[i]),
                      (v, t, (1+radius)*(prefix[-1]-prefix[i]))))
        by_vertex[v] = (v, v+n, s, t)
    for e, (u, v) in split_edges.items():
        base = (1-radius)*edges[e].weight
        a, kind = kinds.get(e, (0, "keep"))
        fee = 2*radius*min(edges[e].weight, edges[reference[a-1]].weight) if a else 0
        if kind in ("start", "end", "both"):
            variable.append(VariableEdge(u, v, base, fee, ranks[a]))
        else:
            fixed.append((u, v, base + (fee if kind == "skip" else 0)))
    return fixed, variable, starts, ends, by_vertex, (1+radius)*prefix[-1]


def split_interval(interval):
    a, b = interval
    if a == b:
        return (interval,)
    mid = (a+b)//2
    return (a, mid), (mid+1, b)


def fixed_price(edge, i, j):
    a = edge.threshold
    if i[0] >= a or j[1] < a:
        return edge.base
    if i[1] < a <= j[0]:
        return edge.base + edge.fee
    return None


def terminal_vertices(starts, ends, i, j):
    return set(starts[i[0]:i[1]+1]) | set(ends[j[0]:j[1]+1])


def shortest_costs(edges, terminals):
    graph = defaultdict(list)
    for u, v, weight in edges:
        graph[u].append((v, weight))
    for u in terminals:
        distances = distance(graph, u)
        for v in terminals:
            if u != v and v in distances:
                yield u, v, distances[v]


def dense_costs(edges, vertices, terminals):
    matrix = {(u, u): 0 for u in vertices}
    for u, v, weight in edges:
        matrix[u, v] = min(matrix.get((u, v), INF), weight)
    for x in vertices:
        for u in vertices:
            left = matrix.get((u, x), INF)
            if left == INF:
                continue
            for v in vertices:
                candidate = left + matrix.get((x, v), INF)
                if candidate < matrix.get((u, v), INF):
                    matrix[u, v] = candidate
    for u, v in product(terminals, repeat=2):
        if u != v and (u, v) in matrix:
            yield u, v, matrix[u, v]


def audit_dense(fixed, variable, starts, ends, block_size):
    results = {}

    def visit(i, j, old_fixed, old_variable, vertices=None):
        retained = terminal_vertices(starts, ends, i, j)
        active, static = [], list(old_fixed)
        for e in old_variable:
            price = fixed_price(e, i, j)
            if price is None:
                retained.update((e.u, e.v))
                active.append(e)
            else:
                static.append((e.u, e.v, price))
        assert len(active) <= i[1]-i[0]+j[1]-j[0]
        compressed = list(shortest_costs(static, retained) if vertices is None
                          else dense_costs(static, vertices, retained))
        if i[0] == i[1] and j[0] == j[1]:
            pair = starts[i[0]], ends[j[0]]
            results[i[0], j[0]] = next((w for u, v, w in compressed if (u, v) == pair), INF)
        else:
            for si, sj in product(split_interval(i), split_interval(j)):
                visit(si, sj, compressed, active, retained)

    k = len(starts)
    intervals = [(a, min(k-1, a+block_size-1)) for a in range(0, k, block_size)]
    for i, j in product(intervals, repeat=2):
        visit(i, j, fixed, variable)
    return results


def audit_tree(fixed, variable, starts, ends, original_bags, parents, by_vertex):
    bags = [set().union(*(by_vertex.get(v, (v,)) for v in bag)) for bag in original_bags]
    nodes = {u: {} for u in range(len(bags))}
    links = {tuple(sorted((u, v))): {} for u, v in enumerate(parents) if v is not None}
    neighbors = {u: set() for u in nodes}
    for u, v in links:
        neighbors[u].add(v)
        neighbors[v].add(u)

    def host(u, v):
        return next(i for i, bag in enumerate(bags) if u in bag and v in bag)

    def insert(table, u, v, price):
        table[u, v] = min(table.get((u, v), INF), price)

    def arcs(table):
        return ((u, v, w) for (u, v), w in table.items())

    for u, v, price in fixed:
        insert(nodes[host(u, v)], u, v, price)
    homes = {v: host(v, v) for v in starts+ends}
    results = {}

    def visit(i, j, old_nodes, old_links, old_neighbors, old_edges):
        static = {u: dict(table) for u, table in old_nodes.items()}
        links = dict(old_links)
        adjacent = {u: set(vs) for u, vs in old_neighbors.items()}
        terminals = terminal_vertices(starts, ends, i, j)
        marked = {homes[x] for x in terminals}
        active = []
        for e, home in old_edges:
            price = fixed_price(e, i, j)
            if price is None:
                marked.add(home)
                active.append((e, home))
            else:
                insert(static[home], e.u, e.v, price)

        queue = [u for u, vs in adjacent.items() if u not in marked and len(vs) <= 2]
        while queue:
            u = queue.pop()
            if u not in adjacent:
                continue
            vs = sorted(adjacent.pop(u))
            assert u not in marked and 1 <= len(vs) <= 2
            local = list(arcs(static.pop(u)))
            external = set().union(*(bags[v] for v in vs))
            for v in vs:
                adjacent[v].remove(u)
                local.extend(arcs(links.pop(tuple(sorted((u, v))))))
            shortcuts = dense_costs(local, bags[u] | external, external)
            if len(vs) == 1:
                for a, b, w in shortcuts:
                    insert(static[vs[0]], a, b, w)
            else:
                a, b = vs
                adjacent[a].add(b)
                adjacent[b].add(a)
                links[a, b] = {(u, v): w for u, v, w in shortcuts}
            queue.extend(v for v in vs if v not in marked and len(adjacent[v]) <= 2)
        assert len(adjacent) <= max(1, 2*len(marked))
        if i[0] == i[1] and j[0] == j[1]:
            assert not active
            graph = defaultdict(list)
            for table in [*static.values(), *links.values()]:
                for u, v, weight in arcs(table):
                    graph[u].append((v, weight))
            results[i[0], j[0]] = distance(graph, starts[i[0]]).get(ends[j[0]], INF)
        else:
            for si, sj in product(split_interval(i), split_interval(j)):
                visit(si, sj, static, links, adjacent, active)

    interval = 0, len(starts)-1
    visit(interval, interval, nodes, links, neighbors, [(e, host(e.u, e.v)) for e in variable])
    return results


def make_graph(rng, n, cyclic):
    bags, parents = [{0, 1}], [None]
    coordinates = [(0, 1)]
    for v in range(2, n):
        parent = rng.randrange(len(bags)) if v % 2 else len(bags)-1
        boundary = rng.sample(sorted(bags[parent]), 2)
        bags.append({*boundary, v})
        parents.append(parent)
        coordinates.extend((u, v) for u in boundary)
    if cyclic:
        coordinates += [(v, u) for u, v in coordinates if rng.random() < .75]
    coordinates += [pair for pair in coordinates if rng.random() < .07]
    rng.shuffle(coordinates)
    edges = [Edge(u, v, F(rng.randrange(1, 13), rng.randrange(1, 4)), j//2)
             for j, (u, v) in enumerate(coordinates)]
    return edges, bags, parents


def audit_planar_pricing(edges, n, p, radius, fixed, variable, starts, by_vertex, expected):
    blocks = {portal: i for i, portal in enumerate(starts)}
    members = [[] for _ in starts]
    prefix = {0: F(0)}
    for index in p:
        e = edges[index]
        prefix[e.head] = prefix[e.tail]+e.weight
    for v, (_, _, portal, _) in by_vertex.items():
        members[blocks[portal]].append(v)
    first = tuple(part[0] for part in members)
    last = tuple(part[-1] for part in members)
    high = 1+radius
    baseline = high*max(prefix.values())
    penalty = baseline+1

    def unsplit(u, v, weight):
        u %= n
        return u, v, weight+penalty*((u in prefix)+(v in prefix))

    fixed_revised = [unsplit(u, v, w) for u, v, w in fixed if u < 2*n and v < 2*n]
    variable_revised = [VariableEdge(*unsplit(u, v, base), fee, a) for u, v, base, fee, a in variable]
    for index in p:
        e = edges[index]
        if by_vertex[e.tail][2] == by_vertex[e.head][2]:
            fixed_revised.append((e.tail, e.head, high*e.weight))
    actual = audit_dense(fixed_revised, variable_revised, first, last, min(3, len(starts)))
    comparisons = 0
    for (i, j), weight in actual.items():
        if i < j:
            target = 2*penalty+high*(prefix[last[j]]-prefix[first[i]])
            assert (weight <= target, weight < target) == (
                expected[i, j] <= baseline, expected[i, j] < baseline
            )
            comparisons += 1
    return comparisons


def audit_mixed_dependencies():
    # Each parallel middle edge can be used before, after, or across its mate.
    edges = [Edge(i, i+1, F(1), i) for i in range(4)]
    edges.extend(Edge(5, 6, F(1), i) for i in range(4))
    for i in range(5):
        edges.extend((Edge(i, 5, F(3), len(edges)),
                      Edge(6, i, F(3), len(edges)+1)))
    reference = tuple(range(4))
    assert {kind for _, kind in parameters(edges, 7, reference)[2].values()} == {"both"}
    args = split_with_portals(edges, 7, reference, F(1, 3))
    fixed, variable, starts, ends, by_vertex, threshold = args
    bags = [{i, i+1, 5, 6} for i in range(4)]
    dense = audit_dense(fixed, variable, starts, ends, 3)
    tree = audit_tree(fixed, variable, starts, ends, bags, (None, 0, 1, 2), by_vertex)
    assert len(dense) == 25 and dense == tree
    assert min(dense.values()) == threshold
    assert min(minimum_gap(edges, reference, q, F(1, 3))
               for q in all_simple_paths(edges, 7, 0, 4) if q != reference) == 0
    print("Cyclic equality case: 25 block pairs with both endpoints controlling weights")


def main():
    rng = Random(910940)
    cases = cells = multiblock = penalized = 0
    for cyclic in (False, True):
        for _ in range(140):
            n = rng.randrange(4, 11)
            edges, bags, parents = make_graph(rng, n, cyclic)
            paths = list(all_simple_paths(edges, n, 0, n-1))
            p = min(paths, key=lambda route: sum(edges[e].weight for e in route))
            for radius in (F(1, 4), F(1, 2), F(4, 5)):
                fixed, variable, starts, ends, by_vertex, threshold = split_with_portals(edges, n, p, radius)
                expected = {}
                for i, j in product(range(len(starts)), repeat=2):
                    graph = defaultdict(list)
                    for u, v, w in fixed:
                        graph[u].append((v, w))
                    for u, v, base, fee, a in variable:
                        graph[u].append((v, base + fee*(i < a <= j)))
                    expected[i, j] = distance(graph, starts[i]).get(ends[j], INF)
                for b in (1, min(2, len(starts)), len(starts)):
                    assert audit_dense(fixed, variable, starts, ends, b) == expected
                assert audit_tree(fixed, variable, starts, ends, bags, parents, by_vertex) == expected
                gap = min((minimum_gap(edges, p, q, radius) for q in paths if q != p), default=INF)
                assert (gap < 0, gap <= 0) == (min(expected.values()) < threshold,
                                                min(expected.values()) <= threshold)
                penalized += audit_planar_pricing(edges, n, p, radius, fixed, variable,
                                                  starts, by_vertex, expected)
                cases += 1
                cells += len(expected)
                multiblock += len(starts) > 1
    assert multiblock > 50
    print(f"Compression: {cases} graph/radius cases ({multiblock} multiblock), {cells} block pairs per method")
    print(f"Planarity-preserving pricing: {penalized} cross-block decisions")
    audit_mixed_dependencies()


if __name__ == "__main__":
    main()
