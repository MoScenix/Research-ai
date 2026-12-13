"""Audit the two-edge reachability parameters, batching and fault queries."""

from collections import defaultdict, deque
from fractions import Fraction as F
from heapq import heappop, heappush
from itertools import combinations, product
from pathlib import Path
from random import Random
from runpy import run_path


research = run_path(str(Path(__file__).with_name("check-regret.py")))
Edge = research["Edge"]
build_reduction = research["build_reduction"]
costs_by_group = research["costs_by_group"]


def path_search(adjacency, source, sink):
    prev = {source: None}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        if u == sink:
            path = []
            while prev[u] is not None:
                u, edge = prev[u]
                path.append(edge)
            return path[::-1]
        for v, edge in adjacency[u]:
            if v not in prev:
                prev[v] = (u, edge)
                queue.append(v)
    return None


def first_labels(adjacency, sources):
    labels = {}
    for vertex, label in sources:
        stack = [vertex]
        while stack:
            u = stack.pop()
            if u not in labels:
                labels[u] = label
                stack.extend(adjacency[u])
    return labels


def split_edges(arcs, n, reference):
    vertices = [0, *(arcs[e][1] for e in reference)]
    on_path = set(vertices)
    chosen = set(reference)
    split = {
        i: (u + n if u in on_path else u, v)
        for i, (u, v) in enumerate(arcs) if i not in chosen
    }
    return vertices, split


def parameters(edges, n, reference):
    vertices, split = split_edges([(e.tail, e.head) for e in edges], n, reference)
    forward = [[] for _ in range(2 * n)]
    backward = [[] for _ in range(2 * n)]
    for u, v in split.values():
        forward[u].append(v)
        backward[v].append(u)
    start = [(v + n, i) for i, v in enumerate(vertices)]
    end = [(v, i) for i, v in enumerate(vertices)]
    start_min = first_labels(forward, start)
    start_max = first_labels(forward, reversed(start))
    end_min = first_labels(backward, end)
    end_max = first_labels(backward, reversed(end))
    marked = {edges[e].group: a for a, e in enumerate(reference, 1)}
    kinds = {}
    for i, (u, v) in split.items():
        a = marked.get(edges[i].group)
        if a is None:
            continue
        if u not in start_min or v not in end_min:
            kinds[i] = (a, "unused")
            continue
        skip = start_min[u] < a <= end_max[v]
        keep = start_max[u] >= a or end_min[v] < a
        if not skip:
            kind = "keep"
        elif not keep:
            kind = "skip"
        elif end_min[v] >= a:
            kind = "start"
        elif start_max[u] < a:
            kind = "end"
        else:
            kind = "both"
        kinds[i] = (a, kind)
    return vertices, split, kinds


def scc_prefixes(residual, paths):
    n = len(residual)
    reverse = [[] for _ in range(n)]
    for u, successors in enumerate(residual):
        for v in successors:
            reverse[v].append(u)
    order = []
    seen = set()

    def finish(u):
        seen.add(u)
        for v in residual[u]:
            if v not in seen:
                finish(v)
        order.append(u)

    for u in range(n):
        if u not in seen:
            finish(u)
    component = first_labels(reverse, ((u, u) for u in reversed(order)))
    members = defaultdict(list)
    for u, root in component.items():
        members[root].append(u)
    reachable_prefix = {root: [-1, -1] for root in members}
    for p, path in enumerate(paths):
        for position, v in enumerate(path):
            reachable_prefix[component[v]][p] = position
    for u in order:
        # Representatives occur in reverse topological order.
        if component[u] != u:
            continue
        current = reachable_prefix[u]
        for v in members[u]:
            for w in residual[v]:
                other = reachable_prefix[component[w]]
                current[0] = max(current[0], other[0])
                current[1] = max(current[1], other[1])
    return [reachable_prefix[component[v]] for v in range(n)]


def fault_oracle(arcs, n, reference):
    vertices, split = split_edges(arcs, n, reference)
    ell = len(reference)
    split_adj = [[] for _ in range(2 * n)]
    for u, v in split.values():
        split_adj[u].append(v)
    labels = first_labels(split_adj, ((v + n, j) for j, v in enumerate(vertices)))
    cover_delta = [0] * (ell + 1)
    for j, v in enumerate(vertices):
        start = labels.get(v, j)
        if start < j:
            cover_delta[start] += 1
            cover_delta[j] -= 1
    coverage = 0
    bridges = set()
    for i, edge in enumerate(reference):
        coverage += cover_delta[i]
        if coverage == 0:
            bridges.add(edge)

    capacity = [1 + (i in bridges) for i in range(len(arcs))]
    flow = [0] * len(arcs)

    def residual_graph():
        adjacency = [[] for _ in range(n)]
        for i, (u, v) in enumerate(arcs):
            if flow[i] < capacity[i]:
                adjacency[u].append((v, (i, 1)))
            if flow[i] > 0:
                adjacency[v].append((u, (i, -1)))
        return adjacency

    for _ in range(2):
        augment = path_search(residual_graph(), 0, n - 1)
        assert augment is not None
        for i, delta in augment:
            flow[i] += delta
    selected_flow = [0] * len(arcs)
    paths = []
    for _ in range(2):
        positive = [[] for _ in range(n)]
        for i, (u, v) in enumerate(arcs):
            if flow[i] > 0:
                positive[u].append((v, i))
        path = path_search(positive, 0, n - 1)
        assert path is not None
        for i in path:
            flow[i] -= 1
            selected_flow[i] += 1
        paths.append([0, *(arcs[i][1] for i in path)])
    flow[:] = selected_flow
    residual = residual_graph()
    has_extra = path_search(residual, 0, n - 1) is not None
    prefixes = scc_prefixes([[v for v, _ in adj] for adj in residual], paths)
    path_index = {target: (p, i)
                  for p, path in enumerate(paths) for i, target in enumerate(path)}

    def survives(failures):
        if bridges.intersection(failures):
            return False
        if len(failures) < 2 or has_extra or any(flow[e] == 0 for e in failures):
            return True
        sources = (0, *(arcs[e][0] for e in failures))
        targets = (n - 1, *(arcs[e][1] for e in failures))
        return any(prefixes[u][p] >= j for u in sources for v in targets
                   for p, j in (path_index[v],))

    return survives


def distance(adjacency, source):
    dist = {source: 0}
    heap = [(0, source)]
    while heap:
        value, u = heappop(heap)
        if value != dist[u]:
            continue
        for v, weight in adjacency[u]:
            offer = value + weight
            if v not in dist or offer < dist[v]:
                dist[v] = offer
                heappush(heap, (offer, v))
    return dist


def doubled_partition_score(edges, n, reference, radius, vertices, split, kinds):
    starts = {0, len(vertices)}
    ends = {0, len(vertices)}
    for a, kind in kinds.values():
        assert kind != "both"
        if kind == "start":
            starts.add(a)
        elif kind == "end":
            ends.add(a)
    starts, ends = sorted(starts), sorted(ends)
    copies = list(product(zip(starts, starts[1:]), zip(ends, ends[1:])))
    adjacency = [[] for _ in range(len(vertices) + 2 * n * len(copies))]
    low, high = 1 - radius, 1 + radius
    for j, e in enumerate(reference):
        adjacency[j].append((j + 1, high * edges[e].weight))
    for block, ((start, stop_start), (end, stop_end)) in enumerate(copies):
        base = len(vertices) + block * 2 * n
        for i in range(start, stop_start):
            adjacency[i].append((base + n + vertices[i], 0))
        for j in range(end, stop_end):
            adjacency[base + vertices[j]].append((j, 0))
        for e, (u, v) in split.items():
            value = low * edges[e].weight
            a, kind = kinds.get(e, (0, "keep"))
            if kind == "skip" or (kind == "start" and start < a) or (kind == "end" and end >= a):
                value += 2 * radius * min(edges[e].weight, edges[reference[a - 1]].weight)
            adjacency[base + u].append((base + v, value))
    return high * sum(edges[e].weight for e in reference) - distance(adjacency, 0)[len(reference)]


def pruned_regret(edges, n, reference, radius, kinds):
    active = sorted({edges[e].group for e, (_, kind) in kinds.items()
                     if kind in ("keep", "start", "end")})
    on_path = set(reference)
    reference_mate = {edges[e].group: edges[e].weight for e in reference}
    low, high = 1-radius, 1+radius
    best = 0
    for choices in product((low, high), repeat=len(active)):
        factor = dict(zip(active, choices))
        adjacency = [[] for _ in range(n)]
        base = 0
        for i, edge in enumerate(edges):
            if i in on_path:
                weight = factor.get(edge.group, high) * edge.weight
                base += weight
            elif edge.group in factor:
                weight = factor[edge.group] * edge.weight
            else:
                weight = low * edge.weight
                weight += 2 * radius * min(edge.weight, reference_mate.get(edge.group, 0))
            adjacency[edge.tail].append((edge.head, weight))
        best = max(best, base - distance(adjacency, 0)[n - 1])
    return best


def audit_faults(rng):
    cases = queries = 0
    small = [(u, v) for u in range(4) for v in range(4) if u != v]
    samples = [(4, [e for e, bit in zip(small, bits) if bit])
               for bits in product((False, True), repeat=len(small))]
    for _ in range(300):
        n = rng.randrange(5, 10)
        arcs = [(u, v) for u in range(n) for v in range(n)
                if u != v and (rng.random() < .3 or v == u + 1)]
        if rng.random() < .5:
            arcs.append(rng.choice(arcs))
        samples.append((n, arcs))
    for n, arcs in samples:
        adjacency = [[] for _ in range(n)]
        for i, (u, v) in enumerate(arcs):
            adjacency[u].append((v, i))
        reference = path_search(adjacency, 0, n - 1)
        if reference is None:
            continue
        survives = fault_oracle(arcs, n, reference)
        for size in (1, 2):
            for failures in combinations(range(len(arcs)), size):
                remaining = [[(v, i) for v, i in adj if i not in failures] for adj in adjacency]
                assert survives(failures) == (path_search(remaining, 0, n - 1) is not None)
                queries += 1
        cases += 1
    print(f"Fixed-pair fault oracle: {cases} graphs, {queries} direct deletion queries")


def audit_parameters(rng):
    cases = scans = endpoint_checks = 0
    kind_count = defaultdict(int)
    for is_dag in (True, False):
        for _ in range(350):
            n = rng.randrange(4, 9)
            arcs = [(u, v) for u in range(n) for v in range(n)
                    if u != v and (not is_dag or u < v) and
                    (rng.random() < .36 or v == u + 1)]
            rng.shuffle(arcs)
            edges = [Edge(u, v, F(rng.randrange(1, 12), rng.randrange(1, 4)), i // 2)
                     for i, (u, v) in enumerate(arcs)]
            outgoing = [[] for _ in range(n)]
            for i, edge in enumerate(edges):
                outgoing[edge.tail].append(i)

            def paths(u, visited, path):
                if u == n - 1:
                    yield path
                else:
                    for e in outgoing[u]:
                        v = edges[e].head
                        if v not in visited:
                            yield from paths(v, visited | {v}, path + (e,))

            routes = list(paths(0, {0}, ()))
            reference = min(routes, key=lambda p: sum(edges[e].weight for e in p))
            vertices, split, kinds = parameters(edges, n, reference)
            index = {v: j for j, v in enumerate(vertices)}
            skipped = defaultdict(set)
            detours = set()
            for path in routes:
                left = start = 0
                for stop, e in enumerate(path, 1):
                    if edges[e].head in index:
                        right = index[edges[e].head]
                        if left < right:
                            part = path[start:stop]
                            detours.add((left, right, part))
                            for f in part:
                                if f in kinds:
                                    a, _ = kinds[f]
                                    skipped[f].add(left < a <= right)
                        left, start = right, stop
            for f, (a, kind) in kinds.items():
                kind_count[kind] += 1
                actual = skipped[f]
                if kind in ("keep", "skip", "unused"):
                    allowed = {"keep": {False}, "skip": {True}, "unused": set()}[kind]
                    assert actual <= allowed
                if is_dag:
                    assert kind != "both"
                    want = (
                        {"keep": {False}, "skip": {True}, "unused": set(),
                         "start": {False, True}, "end": {False, True}}[kind]
                    )
                    assert actual == want
                    assert (False in actual) == any(f in q and reference[a-1] in q for q in routes)
            p_totals = costs_by_group(edges, reference)
            r1_truth = any(any(costs_by_group(edges, q).get(g, 0) < weight
                               for g, weight in p_totals.items()) for q in routes)
            survives = fault_oracle(arcs, n, reference)
            mates = {edges[f].group: f for f in split}
            predicted = False
            for e in reference:
                f = mates.get(edges[e].group)
                failures = (e, f) if f is not None and edges[f].weight >= edges[e].weight else (e,)
                predicted = predicted or survives(failures)
            assert predicted == r1_truth
            endpoint_checks += 1
            if is_dag:
                for radius in (F(1, 3), F(1, 2), F(1)):
                    low, high = 1-radius, 1+radius
                    values = defaultdict(F)
                    for left, right, path in detours:
                        p = costs_by_group(edges, reference[left:right])
                        q = costs_by_group(edges, path)
                        diff = [p.get(g, 0) - q.get(g, 0) for g in p.keys() | q.keys()]
                        gain = sum(max(low * z, high * z) for z in diff)
                        values[left, right] = max(values[left, right], gain)
                    exact = [0]
                    for j in range(1, len(vertices)):
                        exact.append(max(exact[i] + values[i, j] for i in range(j)))
                    assert doubled_partition_score(edges, n, reference, radius,
                                                   vertices, split, kinds) == exact[-1]
                    p = costs_by_group(edges, reference)
                    truth = 0
                    for q in routes:
                        qc = costs_by_group(edges, q)
                        diff = [p.get(g, 0) - qc.get(g, 0) for g in p.keys() | qc.keys()]
                        truth = max(truth, sum(max(low*z, high*z) for z in diff))
                    assert pruned_regret(edges, n, reference, radius, kinds) == truth
                    scans += 1
            cases += 1
    for source in [[], [(0, 1)], [(0, 1), (1, 2)], [(0, 1), (0, 2), (1, 2)]]:
        for kind in ("cut", "independent", "directed"):
            radius = F(1) if kind == "directed" else F(1, 2)
            edges, n, reference, _ = build_reduction(3, source, radius, True, kind)
            _, _, states = parameters(edges, n, reference)
            assert {mode for _, mode in states.values()} <= {"keep", "skip"}
    assert all(kind_count[mode] > 0 for mode in ("start", "end", "both", "skip", "keep"))
    print(f"Detour reachability: {cases} graphs, {scans} batching and regret comparisons, "
          f"{dict(sorted(kind_count.items()))}")
    print(f"Radius-one strict decisions: {endpoint_checks} direct path comparisons")


if __name__ == "__main__":
    generator = Random(444131)
    audit_faults(generator)
    audit_parameters(generator)
