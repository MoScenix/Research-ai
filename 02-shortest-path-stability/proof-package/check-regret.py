"""Check the paired-edge maximum-regret reduction on small source graphs."""

from collections import Counter, defaultdict, deque
from fractions import Fraction
from itertools import combinations, product
from math import gcd
from random import Random
from typing import NamedTuple


class Edge(NamedTuple):
    tail: int
    head: int
    weight: Fraction
    group: int


def build_reduction(vertex_count, source_edges, radius, unit_weights, kind):
    edges = []
    vertex_total = vertex_count + 1
    private_group = 2 * len(source_edges)
    first_slots = [[] for _ in range(vertex_count)]
    second_slots = [[] for _ in range(vertex_count)]
    for index, (u, v) in enumerate(source_edges):
        first_slots[u].append(2 * index)
        second_slots[v].append(2 * index)
        if kind == "cut":
            first_slots[v].append(2 * index + 1)
            second_slots[u].append(2 * index + 1)

    def vertex():
        nonlocal vertex_total
        result = vertex_total
        vertex_total += 1
        return result

    def group():
        nonlocal private_group
        result = private_group
        private_group += 1
        return result

    def chain(start, end, labels, weights):
        route = []
        tail = start
        for index, (label, weight) in enumerate(zip(labels, weights, strict=True)):
            head = end if index == len(labels) - 1 else vertex()
            route.append(len(edges))
            edges.append(Edge(tail, head, weight, label))
            tail = head
        return tuple(route)

    reference = []
    zero_starts = []
    start = 0
    for index in range(vertex_count):
        end = index + 1
        zero = list(first_slots[index])
        one = list(second_slots[index])
        zero_nominal = [Fraction(1)] * len(zero)
        one_nominal = [Fraction(1)] * len(one)
        if kind == "independent":
            p, q = radius.as_integer_ratio()
            low, high = q - p, q + p
            divisor = gcd(low, high)
            modulus = low // divisor
            minimum = max(2, len(zero) + len(one))
            residue = pow(high // divisor, -1, modulus)
            a = minimum + (residue - minimum) % modulus
            b = (high * a - divisor) // low
            zero.extend(group() for _ in range(a - len(zero)))
            one.extend(group() for _ in range(b - len(one)))
            zero_nominal.extend([Fraction(1)] * (a - len(zero_nominal)))
            one_nominal.extend([Fraction(1)] * (b - len(one_nominal)))
        elif radius == 1:
            padding = max(0, len(zero) - len(one) + 1)
            paired = [group(), group()]
            zero.extend(paired)
            one.extend(paired)
            one.extend(group() for _ in range(padding))
            zero_nominal.extend([Fraction(1)] * 2)
            one_nominal.extend([Fraction(1)] * (2 + padding))
        elif unit_weights:
            numerator, denominator = radius.as_integer_ratio()
            low_count = 2 * (denominator - numerator)
            high_count = 2 * (denominator + numerator)
            zero.extend(group() for _ in range(low_count))
            one.extend(group() for _ in range(high_count))
            zero_nominal.extend([Fraction(1)] * low_count)
            one_nominal.extend([Fraction(1)] * high_count)
        else:
            zero.extend([group(), group()])
            one.extend([group(), group()])
            zero_nominal.extend([Fraction(1)] * 2)
            one_nominal.extend([(1 + radius) / (1 - radius)] * 2)
        zero_route = chain(start, end, zero, zero_nominal)
        zero_starts.append(zero_route[0])
        reference.extend(zero_route)
        chain(start, end, one, one_nominal)
        if index + 1 < vertex_count:
            start = vertex()
            reference.extend(chain(end, start, [group()], [Fraction(1)]))
    return edges, vertex_total, tuple(reference), tuple(zero_starts)


def all_paths(edges, size):
    outgoing = [[] for _ in range(size)]
    indegree = [0] * size
    for index, edge in enumerate(edges):
        outgoing[edge.tail].append(index)
        indegree[edge.head] += 1
    assert all(indegree[v] + len(outgoing[v]) <= 3 for v in range(size))
    pending = deque(v for v in range(size) if indegree[v] == 0)
    order = []
    while pending:
        tail = pending.popleft()
        order.append(tail)
        for index in outgoing[tail]:
            head = edges[index].head
            indegree[head] -= 1
            if indegree[head] == 0:
                pending.append(head)
    assert len(order) == size
    assert sum(not successors for successors in outgoing) == 1
    sink = order[-1]
    todo = [(0, ())]
    while todo:
        tail, prefix = todo.pop()
        if tail == sink:
            yield prefix
        else:
            todo.extend((edges[index].head, prefix + (index,)) for index in outgoing[tail])


def costs_by_group(edges, path):
    costs = defaultdict(Fraction)
    for index in path:
        edge = edges[index]
        costs[edge.group] += edge.weight
    return costs


def audit_case(vertex_count, source_edges, radius, unit_weights, enumerate_corners,
               kind="cut"):
    edges, size, reference, zero_starts = build_reduction(
        vertex_count, source_edges, radius, unit_weights, kind
    )
    assert len({(edge.tail, edge.head) for edge in edges}) == len(edges)
    assert all(edge.tail != edge.head and edge.weight > 0 for edge in edges)
    assert max(Counter(edge.group for edge in edges).values()) <= 2
    assert not unit_weights or all(edge.weight == 1 for edge in edges)
    reference_set = set(reference)
    reference_cost = costs_by_group(edges, reference)
    cross = tuple(sorted(reference_cost.keys() & {
        edge.group for index, edge in enumerate(edges) if index not in reference_set
    }))
    low, high = 1 - radius, 1 + radius
    seen_assignments = set()
    corner_checks = 0
    for path in all_paths(edges, size):
        cost = costs_by_group(edges, path)
        if path != reference:
            assert sum(cost.values()) > sum(reference_cost.values())
        difference = {
            key: reference_cost.get(key, 0) - cost.get(key, 0)
            for key in reference_cost.keys() | cost.keys()
        }
        regret = sum(max(low * d, high * d) for d in difference.values())
        if enumerate_corners:
            fixed = sum(
                (high if key in reference_cost else low) * difference[key]
                for key in difference.keys() - set(cross)
            )
            actual = max(
                fixed + sum(factor * difference.get(key, 0)
                            for key, factor in zip(cross, factors, strict=True))
                for factors in product((low, high), repeat=len(cross))
            )
            assert actual == regret
            corner_checks += 1
        used = set(path)
        bits = tuple(index not in used for index in zero_starts)
        assert bits not in seen_assignments
        seen_assignments.add(bits)
        if kind == "independent":
            p, q = radius.as_integer_ratio()
            gain = Fraction(gcd(q-p, q+p), q)
            remaining = {v for v, bit in enumerate(bits) if bit}
            internal = [(u, v) for u, v in source_edges if bits[u] and bits[v]]
            assert regret == gain * len(remaining) - 2 * radius * len(internal)
            for u, v in internal:
                if u in remaining and v in remaining:
                    remaining.remove(v)
            assert len(remaining) * gain >= regret
            assert not any(u in remaining and v in remaining for u, v in source_edges)
        elif kind == "directed":
            assert regret == 2 * sum(bits[u] and not bits[v] for u, v in source_edges)
        else:
            assert regret == 2 * radius * sum(bits[u] != bits[v] for u, v in source_edges)
    assert len(seen_assignments) == 2**vertex_count
    return len(seen_assignments), corner_checks


def batched_relaxed_score(edges, size, reference, radius):
    low, high = 1 - radius, 1 + radius
    vertices = [0, *(edges[e].head for e in reference)]
    on_path = set(vertices)
    reference_set = set(reference)
    candidate = [edge for i, edge in enumerate(edges) if i not in reference_set]
    candidate_groups = {edge.group for edge in candidate}
    boundary = [0, *(i for i, e in enumerate(reference, 1)
                     if edges[e].group in candidate_groups), len(vertices)]

    def relax(initial, shared, block=None):
        outgoing = [[] for _ in range(2 * size)]
        for u, v, weight, group in candidate:
            revised = low * weight + 2 * radius * min(weight, shared.get(group, 0))
            outgoing[2*u + (u in on_path)].append((2*v, revised))
        if block is not None:
            for j in block:
                v = vertices[j]
                outgoing[2*v].append((2*v + 1, 0))
                if j+1 in block:
                    cost = high * edges[reference[j]].weight
                    outgoing[2*v + 1].append((2*vertices[j+1], cost))
        result = dict(initial)
        for u, successors in enumerate(outgoing):
            if u not in result:
                continue
            for v, weight in successors:
                assert u < v
                proposed = result[u] + weight
                if v not in result or proposed < result[v]:
                    result[v] = proposed
        return result

    prefix_cost = {}
    blocks = [range(first, last) for first, last in zip(boundary, boundary[1:])]
    for b, current in enumerate(blocks):
        first = current.start
        entry = {2*vertices[first]: (0 if first == 0 else prefix_cost[first-1]
                                     + high * edges[reference[first-1]].weight)}
        for previous in blocks[:b]:
            shared = costs_by_group(edges, reference[previous.start:first])
            arrivals = relax({2*vertices[i]+1: prefix_cost[i] for i in previous}, shared)
            for j in current:
                dst = 2*vertices[j]
                if dst in arrivals and (dst not in entry or arrivals[dst] < entry[dst]):
                    entry[dst] = arrivals[dst]
        within = relax(entry, {}, current)
        prefix_cost.update((j, within[2*vertices[j]]) for j in current)
    return high * sum(edges[e].weight for e in reference) - prefix_cost[len(reference)]


def audit_dag_approximation():
    rng = Random(70583)
    cases = subsets = 0
    for _ in range(220):
        size = rng.randrange(4, 9)
        coordinates = [(u, v) for u in range(size) for v in range(u+1, size)
                       if rng.random() < .45 or v == u+1]
        rng.shuffle(coordinates)
        edges = [Edge(u, v, Fraction(rng.randrange(1, 9)), i // 2)
                 for i, (u, v) in enumerate(coordinates)]
        # The verification graph may have higher degree than the hardness gadgets.
        successors = [[] for _ in range(size)]
        for i, e in enumerate(edges):
            successors[e.tail].append(i)
        prefixes = [[] for _ in range(size)]
        prefixes[0].append(())
        for u in range(size):
            for e in successors[u]:
                prefixes[edges[e].head].extend(p + (e,) for p in prefixes[u])
        routes = prefixes[-1]
        reference = min(routes, key=lambda path: sum(edges[e].weight for e in path))
        p_index = {0: 0, **{edges[e].head: j for j, e in enumerate(reference, 1)}}

        for radius in (Fraction(1, 3), Fraction(1, 2), Fraction(1)):
            low, high = 1 - radius, 1 + radius

            def regret(p, q):
                pc, qc = costs_by_group(edges, p), costs_by_group(edges, q)
                differences = (pc.get(g, 0) - qc.get(g, 0) for g in pc.keys() | qc.keys())
                return sum(max(low * d, high * d) for d in differences)

            detours = {}
            for path in routes:
                start_index = left = 0
                for pos, edge_id in enumerate(path, 1):
                    head = edges[edge_id].head
                    if head in p_index:
                        right = p_index[head]
                        segment = path[start_index:pos]
                        benefit = regret(reference[left:right], segment)
                        if benefit > detours.get((left, right), (0, ()))[0]:
                            detours[left, right] = benefit, segment
                        start_index, left = pos, right

            plan = [()] * (len(reference) + 1)
            weight = [0] * len(plan)
            for right in range(1, len(plan)):
                plan[right], weight[right] = plan[right-1], weight[right-1]
                for left in range(right):
                    benefit = detours.get((left, right), (0, ()))[0]
                    if weight[left] + benefit > weight[right]:
                        plan[right] = plan[left] + ((left, right),)
                        weight[right] = weight[left] + benefit
            chosen = plan[-1]
            optimum = max(regret(reference, path) for path in routes)
            assert weight[-1] >= optimum
            assert batched_relaxed_score(edges, size, reference, radius) == weight[-1]
            owners = {}
            users = {}
            for i, (left, right) in enumerate(chosen):
                segment = detours[left, right][1]
                owners.update((edges[e].group, (i, edges[e].weight)) for e in reference[left:right])
                users.update((edges[e].group, (i, edges[e].weight)) for e in segment)
            penalties = [
                (i, j, 2 * radius * min(c, f))
                for g, (i, c) in owners.items() if g in users
                for j, f in (users[g],) if i != j
            ]
            gains = {}
            for mask in range(2**len(chosen)):
                result = []
                left = 0
                local = 0
                for i, (a, b) in enumerate(chosen):
                    if mask & (1 << i):
                        benefit, segment = detours[a, b]
                        result.extend(reference[left:a])
                        result.extend(segment)
                        left = b
                        local += benefit
                result.extend(reference[left:])
                assert tuple(result) in routes
                value = regret(reference, result)
                conflict = sum(cost for i, j, cost in penalties
                               if mask & (1 << i) and mask & (1 << j))
                assert value == local - conflict
                gains[mask] = value
                subsets += 1
            if radius == 1:
                assert sum(gains.values()) * 4 >= len(gains) * optimum
            neighbors = {i: set() for i in range(len(chosen))}
            for i, j, _ in penalties:
                neighbors[i].add(j)
                neighbors[j].add(i)
            remaining = set(neighbors)
            order = []
            degree_bound = 0
            while remaining:
                v = min(remaining, key=lambda u: len(neighbors[u] & remaining))
                degree_bound = max(degree_bound, len(neighbors[v] & remaining))
                remaining.remove(v)
                order.append(v)
            colors = {}
            for v in reversed(order):
                blocked = {colors[u] for u in neighbors[v] if u in colors}
                colors[v] = next(c for c in range(degree_bound + 1) if c not in blocked)
            best_color = max((gains[sum(1 << i for i in colors if colors[i] == c)]
                              for c in set(colors.values())), default=0)
            assert best_color * (degree_bound + 1) >= optimum
            cases += 1
    print(f"{cases} DAG approximation cases, {subsets} spliced paths checked")


def main():
    cases = path_count = corners = 0
    for size in range(1, 6):
        possible_edges = list(combinations(range(size), 2))
        radii = [Fraction(1, 2), Fraction(1)]
        if size <= 4:
            radii.extend([Fraction(1, 7), Fraction(2, 3), Fraction(6, 7)])
        for flags in product((False, True), repeat=len(possible_edges)):
            source = [edge for edge, included in zip(possible_edges, flags) if included]
            settings = [(radius, True) for radius in radii]
            if size <= 3:
                settings.extend([
                    (Fraction(1, 2**71 + 1), False),
                    (Fraction(2**83, 2**83 + 1), False),
                ])
            for radius, unit in settings:
                exhaustive = size <= 3 and radius in (Fraction(1, 2), Fraction(1))
                paths, corner_checks = audit_case(size, source, radius, unit, exhaustive)
                cases += 1
                path_count += paths
                corners += corner_checks
    print(f"Max-Cut: {cases} graph/radius cases, {path_count} paths, {corners} corner checks")
    cases = path_count = 0
    for size in range(1, 6):
        possible = list(combinations(range(size), 2))
        for flags in product((False, True), repeat=len(possible)):
            source = [edge for edge, included in zip(possible, flags) if included]
            for radius in (Fraction(1, 2), Fraction(2, 3), Fraction(3, 7)):
                paths, _ = audit_case(size, source, radius, True, False, kind="independent")
                cases += 1
                path_count += paths
    print(f"Independent Set: {cases} graph/radius cases, {path_count} paths")
    cases = path_count = 0
    for size in range(1, 4):
        possible = [(u, v) for u in range(size) for v in range(size) if u != v]
        for flags in product((False, True), repeat=len(possible)):
            source = [edge for edge, included in zip(possible, flags) if included]
            paths, _ = audit_case(size, source, Fraction(1), True, size <= 2, kind="directed")
            cases += 1
            path_count += paths
    print(f"Max-DiCut: {cases} source graphs, {path_count} paths")
    audit_dag_approximation()


if __name__ == "__main__":
    main()
