#!/usr/bin/env python3
"""Exact checks for the two graph constructions. Standard library only."""
from functools import cache
from itertools import combinations
from pathlib import Path
import json

DATA = Path(__file__).with_name('data')


def load_graph(filename):
    data = json.loads((DATA / filename).read_text())
    n = data['vertices']
    edges = [tuple(e) for e in data['edges']]
    assert len(edges) == len(set(edges))
    adj = [set() for _ in range(n)]
    for u, v in edges:
        assert 0 <= u < v < n
        adj[u].add(v)
        adj[v].add(u)
    seen = {0}
    queue = [0]
    for v in queue:
        for u in sorted(adj[v] - seen):
            seen.add(u)
            queue.append(u)
    assert len(seen) == n
    return data, edges, adj


def verify_independent_domination():
    d, edges, adj = load_graph('txgraffiti-42.json')
    n = len(adj)
    assert n == 42 and len(edges) == 63 and all(len(a) == 3 for a in adj)
    matching = [tuple(e) for e in d['matching']]
    used = {u for e in matching for u in e}
    assert len(used) == 2 * len(matching) and set(matching) <= set(edges)
    assert all(u in used or v in used for u, v in edges)
    assert len(matching) == (len(edges) + 4) // 5 == 13
    witness = set(d['independent_dominating_set'])
    assert len(witness) == 14 and all(not (adj[v] & witness) for v in witness)
    assert witness.union(*(adj[v] for v in witness)) == set(range(n))
    closed = [sum(1 << w for w in a | {v}) for v, a in enumerate(adj)]
    allmask = (1 << n) - 1

    @cache
    def extend(covered, left):
        if covered == allmask:
            return True
        uncovered = allmask ^ covered
        if left * 4 < uncovered.bit_count():
            return False
        # Covered is also the forbidden set: selecting a dominated vertex would
        # repeat a selection or violate independence.
        options = min((closed[v] & uncovered for v in range(n)
                       if uncovered & (1 << v)), key=int.bit_count)
        while options:
            bit = options & -options
            options ^= bit
            if extend(covered | closed[bit.bit_length() - 1], left - 1):
                return True
        return False

    assert not extend(0, 13)
    print('TxGraffiti: i(G) = 14, mu*(G) = 13')


def graph6_small(n, edges):
    edge_set = set(edges)
    bits = ''.join(str(int((u, v) in edge_set)) for v in range(n) for u in range(v))
    bits += '0' * ((-len(bits)) % 6)
    return chr(63 + n) + ''.join(chr(63 + int(bits[i:i+6], 2))
                                for i in range(0, len(bits), 6))


def start_wins(adj, target, zombie):
    n = len(adj)
    distance = [[0 if u == v else 1 if v in adj[u] else n
                 for v in range(n)] for u in range(n)]
    for w in range(n):
        for u in range(n):
            for v in range(n):
                distance[u][v] = min(distance[u][v], distance[u][w] + distance[w][v])

    choices = {}
    for p in range(n):
        for e in range(n):
            if p == e:
                continue
            moves = (sorted(q for q in adj[p] if distance[q][e] + 1 == distance[p][e])
                     if zombie else sorted(adj[p] | {p}))
            # A possible capture gives the pursuer a response denying new damage.
            if e in moves:
                continue
            choices[p, e] = [tuple(q * n + s for s in sorted((adj[e] | {e}) - {q}))
                             for q in moves]

    width = n * n
    limit = 1 << n
    reached = bytearray(limit * width)
    target_already = [mask.bit_count() >= target for mask in range(limit)]
    unresolved = []
    for mask in range(limit):
        if target_already[mask]:
            continue
        for (p, e), replies in choices.items():
            after = mask | (1 << e)
            idx = mask * width + p * n + e
            if target_already[after]:
                reached[idx] = 1
            else:
                unresolved.append((idx, after * width, replies))

    while True:
        before = len(unresolved)
        later = []
        for idx, base, replies in unresolved:
            if all(any(reached[base + option] for option in group) for group in replies):
                reached[idx] = 1
            else:
                later.append((idx, base, replies))
        if len(later) == before:
            break
        unresolved = later
    return [any(reached[p * n + e] for e in range(n) if e != p) for p in range(n)]


def verify_zombie_damage():
    d, edges, adj = load_graph('theo-conjecture-22.json')
    assert len(adj) == 9 and len(edges) == 16
    assert graph6_small(len(adj), edges) == d['graph6'] == 'H~CaG^A'
    assert all(any(v in adj[u] for u, v in combinations(triple, 2))
               for nbr in adj for triple in combinations(nbr, 3))
    a = start_wins(adj, 2, False)
    b = start_wins(adj, 3, False)
    c = start_wins(adj, 9, True)
    assert all(a) and not all(b) and all(c)
    print('Theo-Conjecture 22: dmg(G) = 2, zdmg(G) = 9')
    print('Pursuer starts that prevent ordinary damage 3:',
          ', '.join(str(i) for i, win in enumerate(b) if not win))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Do not run the verifier with assertions disabled.')
    verify_independent_domination()
    verify_zombie_damage()

