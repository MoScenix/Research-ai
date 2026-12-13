"""Finite audits of the SCC-span state graph and the Orthogonal Vectors reduction."""

from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
from random import Random
from runpy import run_path


audit_helpers = run_path(str(Path(__file__).with_name("check-reachability.py")))
Edge = audit_helpers["Edge"]
parameters = audit_helpers["parameters"]
distance = audit_helpers["distance"]
costs_by_group = audit_helpers["costs_by_group"]


class Builder:
    def __init__(self):
        self.edges = []
        self.vertex_count = 0
        self.group_count = 0

    def vertex(self):
        result = self.vertex_count
        self.vertex_count += 1
        return result

    def group(self):
        result = self.group_count
        self.group_count += 1
        return result

    def edge(self, u, v, weight=F(1), group=None):
        index = len(self.edges)
        self.edges.append(Edge(u, v, weight, self.group() if group is None else group))
        return index

    def chain(self, u, v, weights, groups):
        route = []
        for i, (weight, group) in enumerate(zip(weights, groups, strict=True)):
            end = v if i == len(weights) - 1 else self.vertex()
            route.append(self.edge(u, end, weight, group))
            u = end
        return route


def ov_reduction(vectors_a, vectors_b, radius, strict):
    n = len(vectors_a)
    d = len(vectors_a[0])
    graph = Builder()
    starts = [graph.vertex() for _ in range(n)]
    terminals = [graph.vertex() for _ in range(n)]
    reference = []
    prefix_x, prefix_y = [0], [0]
    sensor = {}
    for side, portals, prefixes in ((0, starts, prefix_x), (1, terminals, prefix_y)):
        for q in range(n - 1):
            weight_list, group_list = [], []
            for h, opt in product(range(d), range(2)):
                if side == 0:
                    variation = (vectors_a[q][h] - vectors_a[q+1][h]) if opt == 0 else 0
                else:
                    variation = (vectors_b[q+1][h] - vectors_b[q][h]) if opt == 1 else 0
                weight = F(2 + variation) / (2 * radius)
                group = graph.group()
                sensor[side, q, h, opt] = weight, group
                weight_list.append(weight)
                group_list.append(group)
            length = sum(weight_list)
            prefixes.append(prefixes[-1] + length)
            reference.extend(graph.chain(portals[q], portals[q+1], weight_list, group_list))
    switch_index = 2*d*(n-1)
    low, high = 1-radius, 1+radius
    base = 1+3*n*low/radius+high/radius
    bias = F(1, 2) if strict else 0
    middle = (d*base + low*(d+3) + bias) / high
    reference.insert(switch_index, graph.edge(starts[-1], terminals[0], middle))

    merge = [graph.vertex() for _ in range(n)]
    split = [graph.vertex() for _ in range(n)]
    enter, exit_for = {}, {}
    for i in range(n):
        enter[graph.edge(starts[i], merge[i])] = i
        exit_for[graph.edge(split[i], terminals[i])] = i
        if i+1 < n:
            merge_weight = (high*(prefix_x[i+1]-prefix_x[i])-2*d)/low
            split_weight = (high*(prefix_y[i+1]-prefix_y[i])-2*d)/low
            graph.edge(merge[i], merge[i+1], merge_weight)
            graph.edge(split[i], split[i+1], split_weight)
    last = merge[-1]
    for h in range(d):
        fork, join = graph.vertex(), graph.vertex()
        graph.edge(last, fork)
        for opt in range(2):
            pairs = [sensor[side, q, h, opt]
                     for side in range(2) for q in range(n-1)]
            weights, labels = map(list, zip(*pairs))
            constant = vectors_a[-1][h] if opt == 0 else vectors_b[0][h]
            filler = (base + constant - low*sum(weights))/low
            graph.chain(fork, join, weights + [filler], labels + [None])
        last = join
    graph.edge(last, split[0])
    return graph, starts[0], terminals[-1], tuple(reference), enter, exit_for, middle


def all_simple_paths(edges, n, source, target):
    outgoing = [[] for _ in range(n)]
    for i, edge in enumerate(edges):
        outgoing[edge.tail].append(i)

    def visit(u, seen, route):
        if u == target:
            yield route
        else:
            for e in outgoing[u]:
                v = edges[e].head
                if v not in seen:
                    yield from visit(v, seen | {v}, route + (e,))

    return visit(source, {source}, ())


def minimum_gap(edges, p, q, radius):
    a = costs_by_group(edges, p)
    b = costs_by_group(edges, q)
    delta = (b.get(g, 0) - a.get(g, 0) for g in a.keys() | b.keys())
    return sum(x - radius*abs(x) for x in delta)


def audit_one_ov(vectors_a, vectors_b, radius, strict):
    graph, source, target, p, enters, exits, middle = ov_reduction(
        vectors_a, vectors_b, radius, strict
    )
    edges = graph.edges
    assert radius*middle >= 1
    assert all(e.weight > 0 and e.tail != e.head for e in edges)
    assert len({(e.tail, e.head) for e in edges}) == len(edges)
    assert max(Counter(v for e in edges for v in (e.tail, e.head)).values()) <= 3
    assert max(Counter(e.group for e in edges).values()) <= 2
    pending = [0] * graph.vertex_count
    successors = [[] for _ in pending]
    for edge in edges:
        pending[edge.head] += 1
        successors[edge.tail].append(edge.head)
    roots = [v for v in range(graph.vertex_count) if pending[v] == 0]
    processed = 0
    while roots:
        v = roots.pop()
        processed += 1
        for u in successors[v]:
            pending[u] -= 1
            if pending[u] == 0:
                roots.append(u)
    assert processed == graph.vertex_count
    p_cost = sum(edges[e].weight for e in p)
    observed = {}
    routes = 0
    for q in all_simple_paths(edges, graph.vertex_count, source, target):
        if q == p:
            continue
        assert sum(edges[e].weight for e in q) > p_cost
        entry = [enters[e] for e in q if e in enters]
        terminal = [exits[e] for e in q if e in exits]
        assert len(entry) == len(terminal) == 1
        pair = (entry[0], terminal[0])
        value = minimum_gap(edges, p, q, radius)
        observed[pair] = min(observed.get(pair, value), value)
        routes += 1
    n, d = len(vectors_a), len(vectors_a[0])
    assert routes == n*n*2**d
    assert observed == {
        (i, j): sum(x*y for x, y in zip(a, b, strict=True)) - (F(1, 2) if strict else 0)
        for i, a in enumerate(vectors_a) for j, b in enumerate(vectors_b)
    }
    _, _, kinds = parameters(edges, graph.vertex_count, p)
    assert Counter(kind for _, kind in kinds.values()) == Counter({
        "start": 2*d*(n-1), "end": 2*d*(n-1)
    })
    return routes


def assert_treewidth_two(edges, n):
    neighbors = [set() for _ in range(n)]
    for e in edges:
        neighbors[e.tail].add(e.head)
        neighbors[e.head].add(e.tail)
    queue = deque(u for u in range(n) if len(neighbors[u]) <= 2)
    removed = set()
    while queue:
        u = queue.popleft()
        if u in removed or len(neighbors[u]) > 2:
            continue
        adj = neighbors[u]
        if len(adj) == 2:
            v, w = adj
            neighbors[v].add(w)
            neighbors[w].add(v)
        for v in adj:
            neighbors[v].remove(u)
            if len(neighbors[v]) <= 2:
                queue.append(v)
        removed.add(u)
    assert len(removed) == n


def audit_subdivision(a, b, radius, strict):
    graph, source, target, reference, _, _, _ = ov_reduction(a, b, radius, strict)
    edges = graph.edges
    bound = 2*radius.numerator*(radius.denominator**2-radius.numerator**2)
    scale = lcm(*(e.weight.denominator for e in edges))
    assert bound % scale == 0
    unit_graph = Builder()
    unit_graph.vertex_count = graph.vertex_count
    counts = Counter(e.group for e in edges)
    shared = {}
    chains = []
    for e in edges:
        length = e.weight * scale
        assert length.denominator == 1 and length >= 1
        length = int(length)
        if counts[e.group] == 2:
            if e.group not in shared:
                shared[e.group] = [unit_graph.group() for _ in range(length)]
            groups = shared[e.group]
        else:
            groups = [None] * length
        chains.append(unit_graph.chain(e.tail, e.head, [F(1)] * length, groups))
    refined = unit_graph.edges
    assert len(refined) == sum(e.weight * scale for e in edges)
    assert max(Counter(v for e in refined for v in (e.tail, e.head)).values()) == 3
    assert max(Counter(e.group for e in refined).values()) == 2
    assert_treewidth_two(refined, unit_graph.vertex_count)

    def expand(path):
        return tuple(edge for e in path for edge in chains[e])

    unit_reference = expand(reference)
    routes = 0
    for path in all_simple_paths(edges, graph.vertex_count, source, target):
        if path != reference:
            unit_path = expand(path)
            assert len(unit_path) > len(unit_reference)
            assert minimum_gap(refined, unit_reference, unit_path, radius) == (
                scale * minimum_gap(edges, reference, path, radius)
            )
            routes += 1
    return routes


def scc_order(edges, n):
    successors = [[] for _ in range(n)]
    for edge in edges:
        successors[edge.tail].append(edge.head)
    reachable = []
    for start in range(n):
        seen = set()
        stack = [start]
        while stack:
            u = stack.pop()
            if u not in seen:
                seen.add(u)
                stack.extend(successors[u])
        reachable.append(seen)
    rep = [min(u for u in reachable[v] if v in reachable[u]) for v in range(n)]
    comps = sorted(set(rep))
    order = []
    while comps:
        root = next(u for u in comps if all(u not in reachable[v] or u == v for v in comps))
        order.append(root)
        comps.remove(root)
    index = {vertex: i for i, vertex in enumerate(order)}
    return [index[rep[u]] for u in range(n)]


def span_value(edges, n, reference, radius, relaxation):
    vertices, split, kinds = parameters(edges, n, reference)
    order = scc_order(edges, n)
    component = order + order
    original_index = {v: i for i, v in enumerate(vertices)}
    start_spans, end_spans = [], []
    for e, (cut, kind) in kinds.items():
        tail, _ = split[e]
        marker = order[vertices[cut]]
        if kind in ("start", "both"):
            start_spans.append((marker, component[tail], cut))
        if kind in ("end", "both"):
            end_spans.append((component[tail], marker, cut))
    A = [sorted(a for left, right, a in start_spans if left <= c <= right) for c in component]
    B = [sorted(a for left, right, a in end_spans if left <= c <= right) for c in component]
    assert all(left <= right for left, right, _ in start_spans + end_spans)
    per_component = defaultdict(list)
    for i, v in enumerate(vertices):
        per_component[order[v]].append(i)
    infinity = len(vertices)
    graph = defaultdict(list)
    next_master = 2*n
    root = (next_master + infinity, 0, infinity, -1)
    L, H = 1-radius, 1+radius
    cumulative = [0]
    for edge in reference:
        cumulative.append(cumulative[-1] + edges[edge].weight)
    for i, v in enumerate(vertices):
        master = (next_master+i, 0, infinity, -1)
        rank = sum(a <= i for a in A[v+n])
        if relaxation:
            graph[master].append(((v+n, rank, infinity, i), 0))
            if i+1 < len(vertices):
                target = (next_master+i+1, 0, infinity, -1)
                graph[master].append((target, H*edges[reference[i]].weight))
        else:
            graph[root].append(((v+n, rank, infinity, -1), H*cumulative[i]))

        for state in product(range(len(A[v])+1), B[v] + [infinity], [-1, *per_component[order[v]]]):
            r, deadline, remembered = state
            if relaxation and i < deadline and (remembered == -1 or remembered < i):
                graph[v, r, deadline, remembered].append((master, 0))

    for e, (u, v) in split.items():
        cut, kind = kinds.get(e, (0, "keep"))
        penalty = (
            2*radius*min(edges[e].weight, edges[reference[cut-1]].weight) if cut else 0
        )
        start_options = [-1, *per_component[component[u]]] if relaxation else [-1]
        late_at_v = set(A[v])
        for rank, deadline, start in product(range(len(A[u])+1), B[u]+[infinity], start_options):
            late_at_u = A[u][:rank]
            next_rank = sum(a in late_at_v for a in late_at_u)
            early = kind == "end" or cut not in late_at_u
            choices = [(0, deadline)]
            if kind == "skip" or (kind == "start" and early):
                choices = [(penalty, deadline)]
            elif kind in ("end", "both") and early:
                choices = [(penalty, deadline), (0, min(cut, deadline))]
            next_start = start if component[u] == component[v] else -1
            for fee, limit in choices:
                if limit == infinity or component[v] <= order[vertices[limit]]:
                    assert limit == infinity or limit in B[v]
                    graph[u, rank, deadline, start].append(
                        ((v, next_rank, limit, next_start), L*edges[e].weight+fee)
                    )
    if relaxation:
        first = (next_master, 0, infinity, -1)
        last = (next_master+len(reference), 0, infinity, -1)
        score = H*cumulative[-1] - distance(graph, first)[last]
    else:
        result = distance(graph, root)
        score = min(
            (value-H*cumulative[original_index[v]] for (v, _, deadline, _), value in result.items()
             if v in original_index and original_index[v] < deadline),
            default=float("inf")
        )
    return score, max(map(len, A)), max(map(len, B))


def audit_spans(rng):
    comparisons = 0
    for cyclic in (False, True):
        for _ in range(150):
            n = rng.randrange(4, 9)
            coordinates = [(u, v) for u in range(n) for v in range(n)
                           if u != v and (cyclic or u < v) and (v == u+1 or rng.random() < .34)]
            rng.shuffle(coordinates)
            edges = [Edge(u, v, F(rng.randrange(1, 10), rng.randrange(1, 4)), j//2)
                     for j, (u, v) in enumerate(coordinates)]
            paths = list(all_simple_paths(edges, n, 0, n-1))
            p = min(paths, key=lambda route: sum(edges[e].weight for e in route))
            index = {0: 0, **{edges[e].head: j for j, e in enumerate(p, 1)}}
            for radius in (F(1, 3), F(1, 2), F(1)):
                expected = min((minimum_gap(edges, p, q, radius) for q in paths if q != p),
                               default=float("inf"))
                score, _, _ = span_value(edges, n, p, radius, False)
                assert (score < 0) == (expected < 0)
                if radius < 1:
                    assert (score <= 0) == (expected <= 0)
                local = defaultdict(F)
                for q in paths:
                    left = start = 0
                    for end, e in enumerate(q, 1):
                        if edges[e].head in index:
                            right = index[edges[e].head]
                            if left < right:
                                value = -minimum_gap(edges, p[left:right], q[start:end], radius)
                                local[left, right] = max(local[left, right], value)
                            left, start = right, end
                best = [0]
                for j in range(1, len(p)+1):
                    best.append(max(best[i] + local[i, j] for i in range(j)))
                value, _, _ = span_value(edges, n, p, radius, True)
                assert value == best[-1]
                comparisons += 1
    print(f"Span states: {comparisons} decision and relaxed-value comparisons")


def audit_separated_spans():
    graph = Builder()
    first = graph.vertex()
    reference = []
    copies = 64
    for kind in ("start", "end") * copies:
        middle, last, x, y = (graph.vertex() for _ in range(4))
        shared = graph.group()
        reference.append(graph.edge(first, middle, group=shared if kind == "start" else None))
        reference.append(graph.edge(middle, last, group=shared if kind == "end" else None))
        graph.edge(first, x)
        graph.edge(x, y, group=shared)
        graph.edge(y, last)
        if kind == "start":
            graph.edge(middle, x)
        else:
            graph.edge(y, middle)
        first = last
    _, _, kinds = parameters(graph.edges, graph.vertex_count, reference)
    assert Counter(kind for _, kind in kinds.values()) == {"start": copies, "end": copies}
    value, ws, wt = span_value(graph.edges, graph.vertex_count, reference, F(1, 2), True)
    assert (value, ws, wt) == (copies, 1, 1)
    print(f"Localized chain: {copies} groups on each axis, span widths {ws} and {wt}")


def main():
    rng = Random(44890)
    examples = routes = 0
    for strict in (False, True):
        for bits in product((0, 1), repeat=8):
            a = [(bits[0], bits[1]), (bits[2], bits[3])]
            b = [(bits[4], bits[5]), (bits[6], bits[7])]
            routes += audit_one_ov(a, b, F(1, 2), strict)
            examples += 1
        for _ in range(80):
            n, d = rng.randrange(2, 6), rng.randrange(1, 6)
            a, b = ([[rng.randrange(2) for _ in range(d)] for _ in range(n)] for _ in range(2))
            radius = rng.choice((F(1, 113), F(1, 3), F(2, 3), F(99, 100)))
            routes += audit_one_ov(a, b, radius, strict)
            examples += 1
    print(f"Orthogonal Vectors: {examples} graph/radius instances, {routes} competing paths")
    a, b = ((1, 0), (1, 1), (0, 1)), ((0, 1), (1, 0), (1, 1))
    unit_routes = sum(audit_subdivision(a, b, radius, strict)
                      for radius, strict in product((F(1, 3), F(1, 2), F(2, 3)), (False, True)))
    print(f"Unit OV instances: 6 subdivisions of treewidth at most two, {unit_routes} path-gap checks")
    audit_spans(rng)
    audit_separated_spans()


if __name__ == "__main__":
    main()
