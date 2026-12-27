#!/usr/bin/env python3
"""Check the 5-step symmetry-breaking tunnel and the quadratic formula F(S).

Standalone: Python 3 standard library only. Run from the repository root:
    python3 verify/verify_quadratic.py

Part 1. The six graphs
    results/z11_3795.edges -> results/tunnel/tunnel_3783.edges -> tunnel_3791
    -> tunnel_3799 -> tunnel_3805 -> results/aut1_3811.edges
  are checked to have CAISc scores 3795, 3783, 3791, 3799, 3805, 3811, and each
  consecutive pair is checked to differ by exactly one degree-preserving 2-switch.

Part 2. Vertices are labelled 11*i + x with 0 <= i < 9, 0 <= x < 11. The Z/11
  graph 3795 is invariant under sigma: 11*i + x -> 11*i + ((x + 1) mod 11).
  The 11 translates sigma^t of the first tunnel move are applied to the 3795
  graph in every subset S of {0..10} (2^11 = 2048 subsets), and the resulting
  CAISc score is compared with
    F(S) = 3795 - 12|S| - 8 P1(S) + 20 P2(S) - 2 P5(S),
  where P_d(S) = |{x in S : (x + d) mod 11 in S}|.
  The maximum of F over all subsets must be 3811, attained exactly at the 11
  cyclic translates of S = {0, 3, 5, 7, 9}, including shift zero.

Edge-list grammar: one edge per line, exactly two decimal integer endpoints
u v with 0 <= u, v < 99 and u != v; blank lines are ignored. Self-loops,
out-of-range endpoints, lines with any other number of tokens, non-integer
tokens, duplicate edges (including the reverse (v, u) of an earlier (u, v))
and missing or unreadable files are rejected with a non-zero exit status.

The score is computed independently of verify_full99.py: unsatisfied pair
constraints are counted with Python integer bitmasks.
"""
import os
import re
import sys

N = 99
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CHAIN = [
    ("results/z11_3795.edges", 3795),
    ("results/tunnel/tunnel_3783.edges", 3783),
    ("results/tunnel/tunnel_3791.edges", 3791),
    ("results/tunnel/tunnel_3799.edges", 3799),
    ("results/tunnel/tunnel_3805.edges", 3805),
    ("results/aut1_3811.edges", 3811),
]

FAILURES = []


def check(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        FAILURES.append(msg)


_INT = re.compile(r"[+-]?[0-9]+\Z")


def load(rel):
    path = os.path.join(ROOT, rel)
    try:
        with open(path, encoding="ascii") as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        raise ValueError(rel + ": file not found")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError("%s: cannot read file (%s)" % (rel, exc.__class__.__name__))
    adj = [0] * N
    seen = set()
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        fields = line.split()
        if len(fields) != 2:
            raise ValueError("%s:%d: expected exactly two endpoints, got %d token(s)" % (rel, lineno, len(fields)))
        if not (_INT.match(fields[0]) and _INT.match(fields[1])):
            raise ValueError("%s:%d: endpoints must be decimal integers" % (rel, lineno))
        u, v = int(fields[0]), int(fields[1])
        if u == v:
            raise ValueError("%s:%d: self-loop (%d, %d)" % (rel, lineno, u, v))
        if not (0 <= u < N and 0 <= v < N):
            raise ValueError("%s:%d: endpoint out of range 0..%d in (%d, %d)" % (rel, lineno, N - 1, u, v))
        e = (min(u, v), max(u, v))
        if e in seen:
            raise ValueError("%s:%d: duplicate edge (%d, %d)" % (rel, lineno, u, v))
        seen.add(e)
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return tuple(adj)


def edges_of(adj):
    return {(i, j) for i in range(N) for j in range(i + 1, N) if (adj[i] >> j) & 1}


def popcount(x):
    return bin(x).count("1")


def caisc(adj):
    unsat = 0
    for i in range(N):
        for j in range(i + 1, N):
            common = popcount(adj[i] & adj[j])
            target = 1 if (adj[i] >> j) & 1 else 2
            if common != target:
                unsat += 1
    deg_viol = sum(1 for i in range(N) if popcount(adj[i]) != 14)
    return (N - deg_viol) + (N * (N - 1) // 2 - unsat)


def _norm(edges):
    out = set()
    for e in edges:
        u, v = e
        if u == v:
            return None
        out.add((min(u, v), max(u, v)))
    return out


def is_two_switch(before, after):
    """True iff 'after' is obtained from 'before' by one legal 2-switch.

    The two removed edges must be distinct and vertex-disjoint (four distinct
    endpoints), and the two added edges must be distinct, vertex-disjoint, and
    use exactly those same four endpoints, each exactly once.
    """
    before = _norm(before)
    after = _norm(after)
    if before is None or after is None:
        return False
    rem = before - after
    add = after - before
    if len(rem) != 2 or len(add) != 2:
        return False
    rem_ends = [v for e in rem for v in e]
    add_ends = [v for e in add for v in e]
    if len(set(rem_ends)) != 4 or len(set(add_ends)) != 4:
        return False
    if set(add_ends) != set(rem_ends):
        return False
    # The added edges must be absent before the switch and the removed edges
    # absent afterwards; both hold by construction of rem and add. The added
    # edges must also differ from the removed ones, which they do for the same
    # reason. Each of the four endpoints loses one edge and gains one, so all
    # degrees are preserved.
    return True


def sigma(v, t):
    return 11 * (v // 11) + ((v % 11 + t) % 11)


def toggle(adj, e):
    u, v = e
    adj[u] ^= 1 << v
    adj[v] ^= 1 << u


def main():
    print("Part 1: 5-step tunnel")
    graphs = [load(rel) for rel, _ in CHAIN]
    scores = [caisc(g) for g in graphs]
    for (rel, want), got in zip(CHAIN, scores):
        check(got == want, "%s CAISc=%d (expected %d)" % (rel, got, want))
    diffs = [scores[i + 1] - scores[i] for i in range(5)]
    check(diffs == [-12, 8, 8, 6, 6], "score changes along the tunnel: %s (expected [-12, 8, 8, 6, 6])" % diffs)
    for i in range(5):
        a, b = edges_of(graphs[i]), edges_of(graphs[i + 1])
        check(is_two_switch(a, b),
              "step %d is one 2-switch: removed %s, added %s" % (i + 1, sorted(a - b), sorted(b - a)))

    print("Part 2: quadratic formula over the 2^11 translates")
    base = graphs[0]
    base_edges = edges_of(base)
    inv = all(tuple(sorted((sigma(u, 1), sigma(v, 1)))) in base_edges for u, v in base_edges)
    check(inv, "the 3795 graph is invariant under sigma")

    a0, b0 = edges_of(graphs[0]), edges_of(graphs[1])
    rem0 = sorted(a0 - b0)
    add0 = sorted(b0 - a0)

    moves = []
    touched = []
    for t in range(11):
        rem = [tuple(sorted((sigma(u, t), sigma(v, t)))) for u, v in rem0]
        add = [tuple(sorted((sigma(u, t), sigma(v, t)))) for u, v in add0]
        moves.append((rem, add))
        touched.append(set(rem) | set(add))
    disjoint = all(not (touched[s] & touched[t]) for s in range(11) for t in range(s + 1, 11))
    check(disjoint, "the 11 translates touch pairwise disjoint sets of edges")
    applicable = all(all(e in base_edges for e in rem) and all(e not in base_edges for e in add)
                     for rem, add in moves)
    check(applicable, "every translate is a legal 2-switch of the 3795 graph")

    def P(S, d):
        return sum(1 for x in S if (x + d) % 11 in S)

    def F(S):
        return 3795 - 12 * len(S) - 8 * P(S, 1) + 20 * P(S, 2) - 2 * P(S, 5)

    best = -1
    argmax = []
    best_by_size = {}
    mismatches = 0
    for mask in range(1 << 11):
        S = [x for x in range(11) if (mask >> x) & 1]
        adj = list(base)
        for x in S:
            rem, add = moves[x]
            for e in rem:
                toggle(adj, e)
            for e in add:
                toggle(adj, e)
        direct = caisc(adj)
        if direct != F(S):
            mismatches += 1
        if direct > best:
            best, argmax = direct, [tuple(S)]
        elif direct == best:
            argmax.append(tuple(S))
        k = len(S)
        best_by_size[k] = max(best_by_size.get(k, -1), direct)

    check(mismatches == 0, "F(S) equals the direct CAISc score for all 2048 subsets (mismatches=%d)" % mismatches)
    target = tuple(sorted({0, 3, 5, 7, 9}))
    shifts = sorted(tuple(sorted((x + t) % 11 for x in target)) for t in range(11))
    check(best == 3811, "maximum over all 2048 subsets is %d (expected 3811)" % best)
    check(sorted(argmax) == shifts and len(set(shifts)) == 11,
          "maximum attained at exactly %d subsets: the 11 cyclic translates of S={0,3,5,7,9}, including shift zero: %s"
          % (len(argmax), len(argmax) == 11 and sorted(argmax) == shifts))
    row = [best_by_size[k] for k in range(12)]
    print("  best CAISc by |S| = 0..11: " + " ".join(str(v) for v in row))
    check(row == [3795, 3783, 3791, 3799, 3805, 3811, 3809, 3799, 3789, 3777, 3765, 3773],
          "best-by-size table matches the documented values")

    # The endpoint 3811 should be the graph of one of the maximizing subsets.
    found = False
    for S in argmax:
        adj = list(base)
        for x in S:
            rem, add = moves[x]
            for e in rem:
                toggle(adj, e)
            for e in add:
                toggle(adj, e)
        if tuple(adj) == graphs[5]:
            found = True
    check(found, "results/aut1_3811.edges equals the 3795 graph with one maximizing subset applied")

    if FAILURES:
        print("verify_quadratic: %d FAILED" % len(FAILURES))
        return 1
    print("verify_quadratic: ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(1)
