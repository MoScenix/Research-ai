"""Exact-arithmetic audit of the weighted 5-Clique to two-edge stability reduction."""

from collections import Counter, defaultdict
from fractions import Fraction
from heapq import heappop, heappush
from itertools import accumulate, combinations, product
from random import Random
from typing import NamedTuple


class Arc(NamedTuple):
    tail: int
    head: int
    length: Fraction
    group: int


class Builder:
    def __init__(self):
        self.vertices = 0
        self.group_count = 0
        self.arcs = []

    def vertex(self):
        label = self.vertices
        self.vertices += 1
        return label

    def layer(self, size):
        return tuple(self.vertex() for _ in range(size))

    def add_arc(self, tail, head, length, group=None):
        if group is None:
            group = self.group_count
            self.group_count += 1
        self.arcs.append(Arc(tail, head, Fraction(length), group))
        return len(self.arcs)-1


def shortest(graph, source, sink):
    pending = [(0, source)]
    best = {source: 0}
    while pending:
        distance, u = heappop(pending)
        if best[u] != distance:
            continue
        if u == sink:
            return distance
        for v, length in graph[u]:
            candidate = distance+length
            if candidate < best.get(v, float('inf')):
                best[v] = candidate
                heappush(pending, (candidate, v))
    return float('inf')


def build(size, maximum_weight, radius, threshold, weights):
    graph = Builder()
    high, low = 1+radius, 1-radius
    phase_count = size*size
    stride = 10*maximum_weight+2
    schedule = [5*stride*(phase_count-1-i)+stride*(size-1-i//size)
                for i in range(phase_count)]
    upper_schedule = schedule[0]
    base = 1+(2*upper_schedule+10*maximum_weight+1)/(high/low-1)
    start_constant = upper_schedule+1+high*(threshold+1)/radius
    end_constant = upper_schedule+1
    middle = (start_constant+end_constant+18*base+threshold+Fraction(1, 2))/high
    starts, ends = graph.layer(phase_count), graph.layer(phase_count)
    start_gates = [[] for _ in starts]
    end_gates = [[] for _ in ends]
    core_start = graph.vertex()
    previous = core_start

    def core_arc(tail, head, surcharge, gates=None, phase=0):
        length = (base+surcharge)/low
        index = graph.add_arc(tail, head, length)
        if gates is not None and phase:
            gates[phase].append((length, graph.arcs[index].group))

    def start_selector(source, destinations, coordinate):
        for phase in range(phase_count):
            label = divmod(phase, size)[coordinate]
            core_arc(source, destinations[label], stride*(phase_count-1-phase), start_gates, phase)

    def end_selector(sources, target, coordinate):
        for phase in range(phase_count):
            label = divmod(phase, size)[coordinate-2]
            core_arc(sources[label], target, stride*(phase_count-1-phase), end_gates, phase)

    for left, right in product((0, 1), (2, 3)):
        ingress, egress = graph.layer(size), graph.layer(size)
        start_selector(previous, ingress, left)
        for x, y in product(range(size), repeat=2):
            core_arc(ingress[x], egress[y], weights[left, right, x, y])
        previous = graph.vertex()
        end_selector(egress, previous, right)

    ingress, labels_0, labels_1, labels_2, egress = (graph.layer(size) for _ in range(5))
    start_selector(previous, ingress, 1)
    for value, label in product(range(size), repeat=2):
        core_arc(ingress[value], labels_0[label], weights[1, 4, value, label])
        core_arc(labels_2[label], egress[value], weights[3, 4, value, label])
        surcharge = stride*(size-1-value)
        core_arc(labels_0[label], labels_1[label], surcharge+weights[0, 4, value, label],
                 start_gates, value*size)
        core_arc(labels_1[label], labels_2[label], surcharge+weights[2, 4, value, label],
                 end_gates, value*size)
    core_end = graph.vertex()
    end_selector(egress, core_end, 3)

    def reference_segment(portals, gates, phases):
        segment = []
        for phase in phases:
            start, end = portals[phase-1], portals[phase]
            if portals is ends:
                start, end = end, start
            assert gates[phase]
            for i, (length, group) in enumerate(gates[phase]):
                next_vertex = end if i == len(gates[phase])-1 else graph.vertex()
                segment.append(graph.add_arc(start, next_vertex, length, group))
                start = next_vertex
        return segment

    reference = reference_segment(starts, start_gates, range(1, phase_count))
    middle_index = graph.add_arc(starts[-1], ends[-1], middle)
    reference.append(middle_index)
    reference.extend(reference_segment(ends, end_gates, range(phase_count-1, 0, -1)))
    start_suffix, end_suffix = (
        list(accumulate((sum(length for length, _ in phase) for phase in reversed(gates)),
                        initial=0))[::-1]
        for gates in (start_gates, end_gates)
    )
    for i in range(phase_count):
        a, b = divmod(i, size)
        c, d = divmod(i, size)
        entry = high*start_suffix[i+1]+start_constant-schedule[i]+weights[0, 1, a, b]
        exit = high*end_suffix[i+1]+end_constant-schedule[i]+weights[2, 3, c, d]
        graph.add_arc(starts[i], core_start, entry/low)
        graph.add_arc(core_end, ends[i], exit/low)
    return graph, reference, starts, ends, middle_index


def audit(size, maximum_weight, radius, threshold, weights):
    graph, reference, starts, ends, middle_index = build(size, maximum_weight, radius, threshold, weights)
    nominal_graph, no_middle = defaultdict(list), defaultdict(list)
    for index, e in enumerate(graph.arcs):
        assert e.length > 0
        nominal_graph[e.tail].append((e.head, e.length))
        if index != middle_index:
            no_middle[e.tail].append((e.head, e.length))
    ref_length = sum(graph.arcs[index].length for index in reference)
    assert shortest(nominal_graph, starts[0], ends[0]) == ref_length
    assert shortest(no_middle, starts[0], ends[0]) > ref_length
    reference_position = {graph.arcs[index].tail: t for t, index in enumerate(reference)}
    reference_position[ends[0]] = len(reference)
    reference_indices = set(reference)
    outside = [e for index, e in enumerate(graph.arcs) if index not in reference_indices]
    assert len({e.group for e in outside}) == len(outside)
    minimum_gap = float('inf')
    for i, source in enumerate(starts):
        a, b = divmod(i, size)
        for j, sink in enumerate(ends):
            c, d = divmod(j, size)
            segment = reference[reference_position[source]:reference_position[sink]]
            removed_groups = {graph.arcs[index].group: graph.arcs[index].length for index in segment}
            revised_graph = defaultdict(list)
            for edge in outside:
                price = (1-radius)*edge.length+2*radius*min(edge.length, removed_groups.get(edge.group, 0))
                revised_graph[edge.tail].append((edge.head, price))
            gap = shortest(revised_graph, source, sink)-(1+radius)*sum(removed_groups.values())
            expected = min(sum(weights[u, v, labels[u], labels[v]]
                               for u, v in combinations(range(5), 2))
                           for labels in ((a, b, c, d, e) for e in range(size)))
            assert gap == expected-threshold-Fraction(1, 2)
            minimum_gap = min(minimum_gap, gap)
    return minimum_gap


def audit_subcubic_lift(size, radius, threshold, weights):
    graph, reference, starts, ends, middle_index = build(size, 25, radius, threshold, weights)
    outgoing, incoming = defaultdict(list), defaultdict(list)
    for i, edge in enumerate(graph.arcs):
        outgoing[edge.tail].append(i)
        incoming[edge.head].append(i)

    lift = Builder()
    lift.group_count = graph.group_count

    def tree(indices, leaves, inward):
        root = lift.vertex()
        if len(indices) == 1:
            leaves[indices[0]] = root
        elif len(indices) > 1:
            mid = len(indices)//2
            for branch in (indices[:mid], indices[mid:]):
                child = tree(branch, leaves, inward)
                tail, head = (child, root) if inward else (root, child)
                lift.add_arc(tail, head, 1)
        return root

    in_leaves, out_leaves = {}, {}
    in_roots, out_roots = [], []
    for v in range(graph.vertices):
        in_roots.append(tree(incoming[v], in_leaves, True))
        out_roots.append(tree(outgoing[v], out_leaves, False))
        lift.add_arc(in_roots[v], out_roots[v], 1)
    wiring = len(lift.arcs)
    epsilon = Fraction(1, 16*(wiring+1))
    lift.arcs = [Arc(e.tail, e.head, epsilon, e.group) for e in lift.arcs]
    for i, e in enumerate(graph.arcs):
        lift.add_arc(out_leaves[i], in_leaves[i], e.length, e.group)
    assert max(Counter(v for e in lift.arcs for v in (e.tail, e.head)).values()) <= 3
    assert len({(e.tail, e.head) for e in lift.arcs}) == len(lift.arcs)
    assert max(Counter(e.group for e in lift.arcs).values()) <= 2
    assert len(lift.arcs) <= 5*len(graph.arcs)+graph.vertices

    def graph_for(indices):
        result = defaultdict(list)
        for i in indices:
            e = lift.arcs[i]
            result[e.tail].append((e.head, e.length))
        return result

    source, sink = in_roots[starts[0]], out_roots[ends[0]]
    ref = graph_for([*range(wiring), *(wiring+i for i in reference)])
    ref_length = shortest(ref, source, sink)
    all_but_middle = graph_for(i for i in range(len(lift.arcs)) if i != wiring+middle_index)
    contender = shortest(all_but_middle, source, sink)
    assert ref_length < contender < float("inf")


def main():
    rng = Random(483007)
    graph_cases = endpoint_cases = 0
    for size, radius in product((2, 3, 4), (Fraction(1, 10), Fraction(1, 3), Fraction(1, 2), Fraction(19, 20))):
        for _ in range(5):
            max_weight = 25
            weights = {(a, b, i, j):rng.randrange(max_weight+1)
                       for a, b in combinations(range(5), 2)
                       for i, j in product(range(size), repeat=2)}
            optimum = min(sum(weights[a, b, labels[a], labels[b]]
                              for a, b in combinations(range(5), 2))
                          for labels in product(range(size), repeat=5))
            for threshold in (0, optimum-1, optimum, 10*max_weight):
                assert audit(size, max_weight, radius, threshold, weights) == optimum-threshold-Fraction(1, 2)
                graph_cases += 1
                endpoint_cases += size**4
        audit_subcubic_lift(size, radius, optimum, weights)
    print(f"Weighted 5-Clique: {graph_cases} graph/radius/threshold cases, {endpoint_cases} exact endpoint gaps")
    print("Subcubic lift: 12 checks of simplicity, total degree, size, and nominal uniqueness")


if __name__ == '__main__':
    main()
