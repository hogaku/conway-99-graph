#!/usr/bin/env python3
r"""Exact optimality check for the constant-d* complementary-circulant Z/11 K_{4,5} family.

Standalone. The combinatorial part uses only the Python 3 standard library.
The optimality proof uses OR-Tools CP-SAT, which is optional: if OR-Tools is not
installed, the combinatorial checks still run and the CP-SAT step is reported as
skipped (exit status 0), unless --require-cpsat is given or
CONWAY_REQUIRE_CPSAT=1 is set, in which case a missing OR-Tools is a failure.

Usage: python3 verify/verify_z11_k45_optimality.py [results/z11_k45_3960.edges] [--require-cpsat]

Family. The 99 vertices are 11*o + x with orbit o in 0..8 and x in Z/11.
Orbits 0..3 form part A and orbits 4..8 form part B.
  * Each A orbit is the circulant with connection set D_A, a symmetric 4-subset
    of Z/11 \ {0}; each B orbit is the circulant with the complementary set
    D_B = (Z/11 \ {0}) \ D_A.
  * There are no edges between two distinct A orbits or two distinct B orbits.
  * Orbit a in A and orbit b in B are joined by the shift set
    {T[a][b], T[a][b] + d*} mod 11, with one constant d* in {1, ..., 5}.
Every such graph is 14-regular. The parameters are (D_A, d*, T): 10 choices of
D_A, 5 choices of d*, and 4 x 5 shifts T, i.e. the 50 families (D_A, d*).

Checked claims.
  1. For every (D_A, d*), the A-B pairs and the pairs inside one orbit contribute
     the same number of satisfied pair constraints for every T, and the largest
     such constant contribution, counted in Z/11-orbits of pairs, is 233.
  2. Rescaling T by the inverse of d* modulo 11 identifies the A-A and B-B
     contribution for every d* with the case d* = 1.
  3. With d* = 1, CP-SAT proves that the A-A and B-B pairs satisfy at most 118
     Z/11-orbits of pair constraints (status OPTIMAL).
  4. Hence every graph in the family has CAISc <= 99 + 11 * (233 + 118) = 3960.
  5. The witness file attains 3960 and belongs to the family.
"""
import os
import sys
from itertools import combinations

G = 11
NA = 4
NB = 5
N = 99
WITNESS_DEFAULT = "results/z11_k45_3960.edges"

FAILURES = []


def check(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        FAILURES.append(msg)


def symmetric_sets(size):
    pairs = [(d, G - d) for d in range(1, 6)]
    out = []
    for chosen in combinations(range(5), size // 2):
        s = set()
        for i in chosen:
            s.update(pairs[i])
        out.append(frozenset(s))
    return out


def build(DA, dstar, T):
    DB = frozenset(set(range(1, G)) - DA)
    adj = [[0] * N for _ in range(N)]
    for o in range(NA + NB):
        D = DA if o < NA else DB
        for x in range(G):
            for d in D:
                u, v = G * o + x, G * o + (x + d) % G
                adj[u][v] = adj[v][u] = 1
    for a in range(NA):
        for b in range(NB):
            for s in {T[a][b] % G, (T[a][b] + dstar) % G}:
                for x in range(G):
                    u, v = G * a + x, G * (NA + b) + (x + s) % G
                    adj[u][v] = adj[v][u] = 1
    return adj


def pair_stats(adj):
    """Return (satisfied counts by pair class, total satisfied pairs, degree violations)."""
    cn = [[sum(adj[u][w] * adj[v][w] for w in range(N)) for v in range(N)] for u in range(N)]
    deg_viol = sum(1 for u in range(N) if sum(adj[u]) != 14)
    cats = {}
    total = 0
    for u in range(N):
        for v in range(u + 1, N):
            target = 1 if adj[u][v] else 2
            ok = int(cn[u][v] == target)
            total += ok
            ou, ov = u // G, v // G
            tu = "A" if ou < NA else "B"
            tv = "A" if ov < NA else "B"
            if ou == ov:
                key = "self" + tu
            else:
                key = "-".join(sorted(tu + tv))
            cats[key] = cats.get(key, 0) + ok
    return cats, total, deg_viol


def orbit_ok(adj, o1, o2):
    """Number of Z/11 shifts s for which the pairs (o1, x), (o2, x + s) are satisfied."""
    count = 0
    for s in range(G):
        good = True
        for x in range(G):
            u, v = G * o1 + x, G * o2 + (x + s) % G
            c = sum(adj[u][w] * adj[v][w] for w in range(N))
            target = 1 if adj[u][v] else 2
            if c != target:
                good = False
                break
        count += good
    return count


def load_edges(path):
    edges = set()
    with open(path, encoding="ascii") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line:
                continue
            fields = line.split()
            if len(fields) != 2:
                raise ValueError("%s:%d: expected two endpoints" % (path, lineno))
            u, v = int(fields[0]), int(fields[1])
            if u == v or not (0 <= u < N and 0 <= v < N):
                raise ValueError("%s:%d: invalid edge (%d, %d)" % (path, lineno, u, v))
            e = (min(u, v), max(u, v))
            if e in edges:
                raise ValueError("%s:%d: duplicate edge" % (path, lineno))
            edges.add(e)
    return edges


def edge_set(adj):
    return {(u, v) for u in range(N) for v in range(u + 1, N) if adj[u][v]}


def gauge(T):
    """Normalise T so that row 0 and column 0 are zero, by relabelling coordinates in each orbit."""
    R = [[(T[a][b] - T[a][0] - T[0][b] + T[0][0]) % G for b in range(NB)] for a in range(NA)]
    return R


def recover_family(edges):
    """If the edge set is a constant-d* complementary-circulant Z/11 K_{4,5} graph in the
    standard orbit labelling, return (D_A, d*, T); otherwise return None."""
    adj = [[0] * N for _ in range(N)]
    for u, v in edges:
        adj[u][v] = adj[v][u] = 1
    # Invariance under x -> x + 1 inside each orbit.
    sig = lambda v: G * (v // G) + (v % G + 1) % G
    if any((min(sig(u), sig(v)), max(sig(u), sig(v))) not in edges for u, v in edges):
        return None
    DA = frozenset(d for d in range(1, G) if adj[0][d])
    if len(DA) != 4 or any((G - d) not in DA for d in DA):
        return None
    DB = frozenset(set(range(1, G)) - DA)
    for o in range(NA + NB):
        D = frozenset(d for d in range(1, G) if adj[G * o][G * o + d])
        if D != (DA if o < NA else DB):
            return None
    for o1 in range(NA + NB):
        for o2 in range(o1 + 1, NA + NB):
            if (o1 < NA) == (o2 < NA):
                if any(adj[G * o1][G * o2 + s] for s in range(G)):
                    return None
    T = [[0] * NB for _ in range(NA)]
    diffs = set()
    for a in range(NA):
        for b in range(NB):
            S = sorted(s for s in range(G) if adj[G * a][G * (NA + b) + s])
            if len(S) != 2:
                return None
            d = (S[1] - S[0]) % G
            d = min(d, G - d)
            diffs.add(d)
            T[a][b] = S[0] if (S[1] - S[0]) % G == d else S[1]
    if len(diffs) != 1:
        return None
    dstar = diffs.pop()
    if edge_set(build(DA, dstar, T)) != edges:
        return None
    return DA, dstar, T


def max_ok_for_k(k):
    """Maximum, over multisets of k differences, of the number of s with
    sum_b (2[d_b = s] + [d_b = s - 1] + [d_b = s + 1]) = 2. Translation invariant,
    so one difference is fixed to 0."""
    best = 0
    for comb in combinations_with_replacement_local(range(G), k - 1):
        ds = (0,) + comb
        cn = [0] * G
        for d in ds:
            cn[d] += 2
            cn[(d + 1) % G] += 1
            cn[(d - 1) % G] += 1
        best = max(best, sum(1 for x in cn if x == 2))
    return best


def combinations_with_replacement_local(pool, r):
    pool = list(pool)
    n = len(pool)
    if r == 0:
        yield ()
        return
    idx = [0] * r
    while True:
        yield tuple(pool[i] for i in idx)
        j = r - 1
        while j >= 0 and idx[j] == n - 1:
            j -= 1
        if j < 0:
            return
        idx[j:] = [idx[j] + 1] * (r - j)


def formula_dyn(T, dstar):
    """A-A and B-B satisfied orbit count from the difference formula used by the CP-SAT model."""
    aa = 0
    for a1 in range(NA):
        for a2 in range(a1 + 1, NA):
            dd = [(T[a1][b] - T[a2][b]) % G for b in range(NB)]
            for s in range(G):
                cn = sum(2 * (dd[b] == s) + (dd[b] == (s - dstar) % G) + (dd[b] == (s + dstar) % G) for b in range(NB))
                aa += cn == 2
    bb = 0
    for b1 in range(NB):
        for b2 in range(b1 + 1, NB):
            dd = [(T[a][b2] - T[a][b1]) % G for a in range(NA)]
            for s in range(G):
                cn = sum(2 * (dd[a] == s) + (dd[a] == (s - dstar) % G) + (dd[a] == (s + dstar) % G) for a in range(NA))
                bb += cn == 2
    return aa, bb


def direct_dyn(adj):
    aa = sum(orbit_ok(adj, a1, a2) for a1 in range(NA) for a2 in range(a1 + 1, NA))
    bb = sum(orbit_ok(adj, NA + b1, NA + b2) for b1 in range(NB) for b2 in range(b1 + 1, NB))
    return aa, bb


def solve_cpsat(max_aa_pair, max_bb_pair, time_limit):
    from ortools.sat.python import cp_model

    model = cp_model.CpModel()
    T = [[model.NewConstant(0) if (a == 0 or b == 0) else model.NewIntVar(0, G - 1, "T_%d_%d" % (a, b))
          for b in range(NB)] for a in range(NA)]

    # Symmetry breaking. Permuting the rows 1..3 and the columns 1..4 preserves the
    # gauge (row 0 and column 0 stay zero) and preserves the objective. Move a row
    # containing a minimum free entry to row 1, move that entry to column 1, then
    # sort the remaining columns 2..4 by row 1 and rows 2..3 by column 1.
    for a in range(1, NA):
        for b in range(1, NB):
            if not (a == 1 and b == 1):
                model.Add(T[1][1] <= T[a][b])
    for b in range(1, NB - 1):
        model.Add(T[1][b] <= T[1][b + 1])
    for a in range(1, NA - 1):
        model.Add(T[a][1] <= T[a + 1][1])

    def indicators(expr_terms, name):
        """expr_terms: list of (variable, coefficient). Returns booleans ind[d] <=> sum == d mod 11."""
        diff = model.NewIntVar(0, G - 1, "diff_" + name)
        wrap = model.NewIntVar(-1, 1, "wrap_" + name)
        model.Add(sum(c * v for v, c in expr_terms) + G * wrap == diff)
        inds = [model.NewBoolVar("ind_%s_%d" % (name, d)) for d in range(G)]
        model.AddExactlyOne(inds)
        for d in range(G):
            model.Add(diff == d).OnlyEnforceIf(inds[d])
            model.Add(diff != d).OnlyEnforceIf(inds[d].Not())
        return inds

    ok_aa = []
    for a1 in range(NA):
        for a2 in range(a1 + 1, NA):
            daa = [indicators([(T[a1][b], 1), (T[a2][b], -1)], "aa_%d_%d_%d" % (a1, a2, b)) for b in range(NB)]
            pair_oks = []
            for s in range(G):
                cn = model.NewIntVar(0, 4 * NB, "cn_aa_%d_%d_%d" % (a1, a2, s))
                model.Add(cn == sum(2 * daa[b][s] + daa[b][(s - 1) % G] + daa[b][(s + 1) % G] for b in range(NB)))
                ok = model.NewBoolVar("ok_aa_%d_%d_%d" % (a1, a2, s))
                model.Add(cn == 2).OnlyEnforceIf(ok)
                model.Add(cn != 2).OnlyEnforceIf(ok.Not())
                pair_oks.append(ok)
            model.Add(sum(pair_oks) <= max_aa_pair)
            ok_aa.extend(pair_oks)

    ok_bb = []
    for b1 in range(NB):
        for b2 in range(b1 + 1, NB):
            dbb = [indicators([(T[a][b2], 1), (T[a][b1], -1)], "bb_%d_%d_%d" % (b1, b2, a)) for a in range(NA)]
            pair_oks = []
            for s in range(G):
                cn = model.NewIntVar(0, 4 * NA, "cn_bb_%d_%d_%d" % (b1, b2, s))
                model.Add(cn == sum(2 * dbb[a][s] + dbb[a][(s - 1) % G] + dbb[a][(s + 1) % G] for a in range(NA)))
                ok = model.NewBoolVar("ok_bb_%d_%d_%d" % (b1, b2, s))
                model.Add(cn == 2).OnlyEnforceIf(ok)
                model.Add(cn != 2).OnlyEnforceIf(ok.Not())
                pair_oks.append(ok)
            model.Add(sum(pair_oks) <= max_bb_pair)
            ok_bb.extend(pair_oks)

    model.Maximize(sum(ok_aa) + sum(ok_bb))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = int(os.environ.get("CONWAY_CPSAT_WORKERS", "8"))
    solver.parameters.max_time_in_seconds = time_limit
    status = solver.Solve(model)
    result = {
        "status": solver.StatusName(status),
        "wall": solver.WallTime(),
        "branches": solver.NumBranches(),
        "conflicts": solver.NumConflicts(),
    }
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result["objective"] = int(round(solver.ObjectiveValue()))
        result["bound"] = solver.BestObjectiveBound()
        result["T"] = [[solver.Value(T[a][b]) for b in range(NB)] for a in range(NA)]
        result["aa"] = sum(solver.Value(v) for v in ok_aa)
        result["bb"] = sum(solver.Value(v) for v in ok_bb)
    return result


def main(argv):
    require = "--require-cpsat" in argv or os.environ.get("CONWAY_REQUIRE_CPSAT") == "1"
    args = [a for a in argv if a != "--require-cpsat"]
    witness = args[0] if args else WITNESS_DEFAULT
    time_limit = float(os.environ.get("CONWAY_CPSAT_TIME_LIMIT", "900"))

    print("== 1. Constant part of the score over the 50 families (D_A, d*) ==")
    zero = [[0] * NB for _ in range(NA)]
    families = []
    const_ok = {}
    regular = True
    lock = True
    for DA in symmetric_sets(4):
        for dstar in range(1, 6):
            cats, total, deg_viol = pair_stats(build(DA, dstar, zero))
            regular = regular and deg_viol == 0
            lock = lock and cats.get("A-B", 0) == 4 * 5 * G * G
            const_ok[(DA, dstar)] = (cats.get("A-B", 0) + cats.get("selfA", 0) + cats.get("selfB", 0)) // G
            families.append((DA, dstar))
    check(len(families) == 50, "there are %d families (D_A, d*)" % len(families))
    check(regular, "every family member built here is 14-regular")
    check(lock, "all 2,420 A-B pairs are satisfied in every family (checked at T = 0)")
    best_const = max(const_ok.values())
    best_fams = sorted((sorted(DA), d) for (DA, d), v in const_ok.items() if v == best_const)
    check(best_const == 233, "maximum constant contribution is %d of 265 Z/11-orbits of A-B and within-orbit pairs (expected 233)" % best_const)
    expected_best = sorted([(sorted({1, 2, 9, 10}), 1), (sorted({1, 2, 9, 10}), 4),
                            (sorted({2, 4, 7, 9}), 2), (sorted({2, 4, 7, 9}), 3),
                            (sorted({3, 4, 7, 8}), 4), (sorted({3, 4, 7, 8}), 5),
                            (sorted({3, 5, 6, 8}), 1), (sorted({3, 5, 6, 8}), 3),
                            (sorted({1, 5, 6, 10}), 2), (sorted({1, 5, 6, 10}), 5)])
    check(best_fams == sorted(expected_best), "the maximum 233 is attained by exactly %d families, the unit multiples of (D_A = {+-1, +-2}, d* in {1, 4})" % len(best_fams))

    # The constant part does not depend on T: compare random T against T = 0 by direct scoring.
    import random
    rng = random.Random(20261228)
    indep = True
    for _ in range(30):
        DA, dstar = rng.choice(families)
        T = [[rng.randrange(G) for _ in range(NB)] for _ in range(NA)]
        cats, _, _ = pair_stats(build(DA, dstar, T))
        if (cats.get("A-B", 0) + cats.get("selfA", 0) + cats.get("selfB", 0)) // G != const_ok[(DA, dstar)]:
            indep = False
    check(indep, "the constant contribution is unchanged for 30 random shift matrices T")

    print()
    print("== 2. Difference formula and rescaling to d* = 1 ==")
    formula_ok = True
    rescale_ok = True
    for _ in range(40):
        DA, dstar = rng.choice(families)
        T = [[rng.randrange(G) for _ in range(NB)] for _ in range(NA)]
        adj = build(DA, dstar, T)
        direct = direct_dyn(adj)
        if formula_dyn(T, dstar) != direct:
            formula_ok = False
        inv = pow(dstar, -1, G)
        T1 = [[(inv * T[a][b]) % G for b in range(NB)] for a in range(NA)]
        if direct_dyn(build(DA, 1, T1)) != direct:
            rescale_ok = False
    check(formula_ok, "the difference formula equals the directly counted A-A and B-B orbit score for 40 random instances")
    check(rescale_ok, "T -> (d*)^-1 T maps the A-A and B-B orbit score for d* to the score for d* = 1 (40 random instances)")

    max_aa_pair = max_ok_for_k(NB)
    max_bb_pair = max_ok_for_k(NA)
    check(max_aa_pair == 9 and max_bb_pair == 7,
          "single-pair bounds at d* = 1: each A-A orbit pair satisfies at most %d of 11 shifts, each B-B orbit pair at most %d of 11" % (max_aa_pair, max_bb_pair))

    print()
    print("== 3. Witness ==")
    try:
        wedges = load_edges(witness)
    except (OSError, ValueError) as exc:
        check(False, "cannot read witness: %s" % exc)
        wedges = None
    witness_dyn = None
    if wedges is not None:
        fam = recover_family(wedges)
        check(fam is not None, "%s is a constant-d* complementary-circulant Z/11 K_{4,5} graph" % witness)
        wadj = [[0] * N for _ in range(N)]
        for u, v in wedges:
            wadj[u][v] = wadj[v][u] = 1
        cats, total, deg_viol = pair_stats(wadj)
        wcaisc = (N - deg_viol) + total
        check(wcaisc == 3960 and deg_viol == 0, "witness CAISc = %d / 4950, deg_viol = %d" % (wcaisc, deg_viol))
        if fam is not None:
            DA, dstar, T = fam
            witness_dyn = sum(direct_dyn(wadj))
            print("  witness parameters: D_A = %s, d* = %d, gauge-normalised T = %s" % (sorted(DA), dstar, gauge(T)))
            check(const_ok[(DA, dstar)] == 233, "witness family (D_A, d*) has constant contribution %d" % const_ok[(DA, dstar)])
            check(witness_dyn == 118, "witness A-A and B-B satisfied orbit count dyn_ok = %d (A-A %d, B-B %d)" % ((witness_dyn,) + direct_dyn(wadj)))
            check(wcaisc == N + G * (const_ok[(DA, dstar)] + witness_dyn), "witness CAISc = 99 + 11 * (const_ok + dyn_ok)")

    print()
    print("== 4. CP-SAT optimality for d* = 1 ==")
    try:
        import ortools  # noqa: F401
        have = True
    except ImportError:
        have = False
    if not have:
        msg = "OR-Tools is not installed; CP-SAT optimality step skipped (install with: python3 -m pip install ortools)"
        if require:
            check(False, msg + " [required]")
        else:
            print("  SKIP  " + msg)
    else:
        res = solve_cpsat(max_aa_pair, max_bb_pair, time_limit)
        print("  CP-SAT status %s in %.2f s, branches %d, conflicts %d" % (res["status"], res["wall"], res["branches"], res["conflicts"]))
        check(res["status"] == "OPTIMAL", "CP-SAT finished with status OPTIMAL (a time limit or early stop does not prove optimality)")
        if "objective" in res:
            print("  objective dyn_ok = %d, best bound = %s" % (res["objective"], res["bound"]))
            check(res["objective"] == 118, "maximum dyn_ok = %d (expected 118)" % res["objective"])
            T = res["T"]
            print("  optimal T (d* = 1): %s" % T)
            direct = direct_dyn(build(frozenset({1, 2, 9, 10}), 1, T))
            check(sum(direct) == res["objective"], "direct scoring of the CP-SAT solution gives dyn_ok = %d" % sum(direct))
            best = N + G * (best_const + res["objective"])
            check(res["status"] == "OPTIMAL" and best == 3960,
                  "maximum CAISc over all 50 constant-d* families = 99 + 11 * (%d + %d) = %d / 4950" % (best_const, res["objective"], best))

    print()
    if FAILURES:
        print("verify_z11_k45_optimality: %d FAILED" % len(FAILURES))
        return 1
    print("verify_z11_k45_optimality: ALL CHECKS PASSED" + ("" if have else " (CP-SAT step skipped)"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
