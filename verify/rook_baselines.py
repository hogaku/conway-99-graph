#!/usr/bin/env python3
"""Score two rook-graph baselines for the CAISc partial-score benchmark.

Standalone: Python 3 standard library only. The score is computed by the
repository's own checker, verify/verify_full99.py.

Baselines:
  * rook_9x11: the 9 x 11 rook graph. Vertices are the cells of a 9 x 11 grid;
    two distinct cells are adjacent exactly when they share a row or a column.
  * rook_10x10_minus_vertex: the 10 x 10 rook graph with one vertex deleted.
    Thakkar & Severini, arXiv:2608.11211v3, Section 2.1, state that this graph
    scores 3888/4950 = 78.5%.

Usage: python3 verify/rook_baselines.py
Exits non-zero if either score differs from the expected value.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_full99 as vf  # noqa: E402


def _no_automorphism_check(adj, dreadnaut_path=None):
    # The baselines only need the score. Their automorphism groups are large,
    # and dreadnaut prints such orders in rounded scientific notation, which
    # verify_full99 rightly refuses to treat as an exact integer.
    return {"aut_size": None, "canon_hash": None}


vf.nauty_aut_and_canon = _no_automorphism_check


def rook_edges(rows, cols, deleted=None):
    cells = [(r, c) for r in range(rows) for c in range(cols) if (r, c) != deleted]
    edges = []
    for i, (r1, c1) in enumerate(cells):
        for j in range(i + 1, len(cells)):
            r2, c2 = cells[j]
            if r1 == r2 or c1 == c2:
                edges.append((i, j))
    return len(cells), edges


def score(n, edges, tmpdir, name):
    path = os.path.join(tmpdir, name + ".edges")
    with open(path, "w", encoding="ascii") as f:
        for u, v in edges:
            f.write("%d %d\n" % (u, v))
    res = vf.verify_file(path, 99)
    if res["n"] != n:
        raise SystemExit("FAIL: %s has %d vertices" % (name, res["n"]))
    return res


def main():
    cases = [
        ("rook_9x11", rook_edges(9, 11), 3960,
         dict(deg14=0, lam_ok=0, mu_ok=3960)),
        ("rook_10x10_minus_vertex", rook_edges(10, 10, deleted=(0, 0)), 3888, None),
    ]
    bad = 0
    with tempfile.TemporaryDirectory() as tmpdir:
        for name, (n, edges), want, detail in cases:
            res = score(n, edges, tmpdir, name)
            deg14 = res["n"] - res["deg_viol"]
            errs = []
            if res["caisc"] != want:
                errs.append("CAISc %d, expected %d" % (res["caisc"], want))
            if detail is not None:
                got = dict(deg14=deg14, lam_ok=res["lam_ok"], mu_ok=res["mu_ok"])
                for k, v in detail.items():
                    if got[k] != v:
                        errs.append("%s %d, expected %d" % (k, got[k], v))
            bad += bool(errs)
            print("%s  %s: n=%d edges=%d CAISc=%d/%d (%.4f%%) degree-14 vertices=%d lam_ok=%d/%d mu_ok=%d/%d%s"
                  % ("PASS" if not errs else "FAIL", name, res["n"], res["edges"],
                     res["caisc"], res["caisc_total"], res["caisc_pct"], deg14,
                     res["lam_ok"], res["lam_total"], res["mu_ok"], res["mu_total"],
                     "" if not errs else "  [" + "; ".join(errs) + "]"))
    if bad:
        print("ROOK BASELINES FAILED")
        return 1
    print("ROOK BASELINES OK: rook_9x11 = 3960, rook_10x10_minus_vertex = 3888")
    return 0


if __name__ == "__main__":
    sys.exit(main())
