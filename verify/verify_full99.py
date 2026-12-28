#!/usr/bin/env python3
"""Independent CPU verifier of the CAISc partial score, the squared error SE, the triangle count and the number of vertices whose neighbourhood induces 7K_2, plus the nauty/dreadnaut automorphism order and canonical hash, for 99-vertex graphs.

Standalone: Python 3 standard library only.
Usage: python3 verify/verify_full99.py <graph.edges> [...]

Edge-list grammar: one edge per line, exactly two decimal integer endpoints
u v with 0 <= u, v < 99 and u != v; blank lines are ignored. Self-loops,
out-of-range endpoints, lines with any other number of tokens, non-integer
tokens, duplicate edges (including the reverse (v, u) of an earlier (u, v))
and missing or unreadable files are rejected with a non-zero exit status.

Automorphism orders: dreadnaut is taken from CONWAY_DREADNAUT if set, otherwise
from PATH. If dreadnaut is absent, aut_size and canon_hash are null, unless
CONWAY_REQUIRE_NAUTY=1, in which case the run fails. If dreadnaut is named by
CONWAY_DREADNAUT but not found, fails, times out, or prints output that cannot
be parsed, the run fails. A group order printed in scientific notation is
accepted only when that notation determines the integer exactly; otherwise the
run fails instead of reporting a rounded value.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from decimal import Decimal, InvalidOperation

# Standalone matrix-level strongly regular graph checker (Python 3 standard library only).
def check_srg(adj, v, k, lam, mu):
    """Return {'ok': bool, 'errors': [...], ...}. adj must be a v x v 0/1 matrix."""
    errors = []
    n = len(adj)
    if n != v:
        return {"ok": False, "errors": [f"matrix has {n} rows, expected {v}"]}
    for i in range(n):
        if len(adj[i]) != n:
            return {"ok": False, "errors": [f"row {i} has length {len(adj[i])}, expected {n}"]}
    for i in range(n):
        for j in range(n):
            if adj[i][j] not in (0, 1):
                errors.append(f"entry ({i},{j}) is not 0/1")
            if i == j and adj[i][j] != 0:
                errors.append(f"diagonal ({i},{i}) nonzero")
            if adj[i][j] != adj[j][i]:
                errors.append(f"not symmetric at ({i},{j})")
    if errors:
        return {"ok": False, "errors": errors[:20]}

    degrees = [sum(adj[i]) for i in range(n)]
    for i, d in enumerate(degrees):
        if d != k:
            errors.append(f"vertex {i} has degree {d}, expected {k}")

    lam_hist = {}
    mu_hist = {}
    for i in range(n):
        for j in range(i + 1, n):
            common = 0
            for w in range(n):
                if adj[i][w] and adj[j][w]:
                    common += 1
            if adj[i][j]:
                lam_hist[common] = lam_hist.get(common, 0) + 1
                if common != lam:
                    errors.append(f"adjacent pair ({i},{j}) has {common} common neighbours, expected {lam}")
            else:
                mu_hist[common] = mu_hist.get(common, 0) + 1
                if common != mu:
                    errors.append(f"non-adjacent pair ({i},{j}) has {common} common neighbours, expected {mu}")
    return {
        "ok": not errors,
        "params": {"v": v, "k": k, "lambda": lam, "mu": mu},
        "edges": sum(degrees) // 2,
        "lambda_histogram": {str(a): b for a, b in sorted(lam_hist.items())},
        "mu_histogram": {str(a): b for a, b in sorted(mu_hist.items())},
        "num_errors": len(errors),
        "errors": errors[:20],
    }

_INT = re.compile(r"[+-]?[0-9]+\Z")

def parse_edge_lines(lines, path, n=99):
    """Strictly parse edge-list lines. Return the set of edges as (u, v) with u < v."""
    edges = set()
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        fields = line.split()
        if len(fields) != 2:
            raise ValueError(f"{path}:{lineno}: expected exactly two endpoints, got {len(fields)} token(s)")
        if not (_INT.match(fields[0]) and _INT.match(fields[1])):
            raise ValueError(f"{path}:{lineno}: endpoints must be decimal integers")
        u, v = int(fields[0]), int(fields[1])
        if u == v:
            raise ValueError(f"{path}:{lineno}: self-loop ({u}, {v})")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"{path}:{lineno}: endpoint out of range 0..{n - 1} in ({u}, {v})")
        e = (min(u, v), max(u, v))
        if e in edges:
            raise ValueError(f"{path}:{lineno}: duplicate edge ({u}, {v})")
        edges.add(e)
    return edges

def load_edges_99(path: str, n: int = 99):
    try:
        with open(path, encoding="ascii") as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        raise ValueError(f"{path}: file not found")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"{path}: cannot read file ({exc.__class__.__name__})")
    adj = [[0] * n for _ in range(n)]
    for u, v in parse_edge_lines(lines, path, n):
        adj[u][v] = 1
        adj[v][u] = 1
    return adj

class AutomorphismError(RuntimeError):
    pass

def parse_group_order(s: str) -> int:
    """Parse a dreadnaut grpsize exactly. Plain integers are exact. Scientific
    notation is expanded exactly with decimal arithmetic and accepted only if it
    denotes an integer and carries enough significant digits to determine it."""
    if re.fullmatch(r"[0-9]+", s):
        return int(s)
    m = re.fullmatch(r"([0-9]+)(?:\.([0-9]+))?[eE]([+-]?[0-9]+)", s)
    if not m:
        raise AutomorphismError(f"unrecognised dreadnaut group order: {s!r}")
    intpart, frac, exp = m.group(1), m.group(2) or "", int(m.group(3))
    digits = (intpart + frac).lstrip("0")
    try:
        value = Decimal(intpart + ("." + frac if frac else "")).scaleb(exp)
    except InvalidOperation:
        raise AutomorphismError(f"unrecognised dreadnaut group order: {s!r}")
    if value != value.to_integral_value():
        raise AutomorphismError(f"dreadnaut group order {s!r} is not an integer")
    exact = int(value)
    # Trailing zeros appended by the exponent are not significant digits, so the
    # printed notation only pins the integer down if it has at least as many
    # significant digits as the integer itself.
    if len(digits.rstrip("0")) < len(str(exact)):
        raise AutomorphismError(
            f"dreadnaut printed the group order in rounded scientific notation ({s!r}); "
            "refusing to report it as an exact integer")
    return exact

def find_dreadnaut(dreadnaut_path=None):
    """Return the dreadnaut executable, or None if it is optional and absent."""
    configured = dreadnaut_path if dreadnaut_path is not None else os.environ.get("CONWAY_DREADNAUT")
    required = os.environ.get("CONWAY_REQUIRE_NAUTY") == "1"
    if configured:
        exe = shutil.which(configured)
        if exe is None:
            raise AutomorphismError(f"dreadnaut executable named by CONWAY_DREADNAUT not found or not executable: {configured}")
        return exe
    exe = shutil.which("dreadnaut")
    if exe is None:
        if required:
            raise AutomorphismError("dreadnaut is required (CONWAY_REQUIRE_NAUTY=1) but was not found on PATH")
        return None
    return exe

def nauty_aut_and_canon(adj, dreadnaut_path=None):
    exe = find_dreadnaut(dreadnaut_path)
    if exe is None:
        return {"aut_size": None, "canon_hash": None}
    n = len(adj)
    lines = [f"n={n} g"]
    for i in range(n):
        nbrs = [str(j) for j in range(n) if adj[i][j]]
        lines.append(" ".join(nbrs) + (";" if i < n - 1 else "."))
    lines.append("c x z q")
    inp = "\n".join(lines) + "\n"
    try:
        p = subprocess.run([exe], input=inp, text=True, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        raise AutomorphismError("dreadnaut timed out")
    except OSError as exc:
        raise AutomorphismError(f"could not run dreadnaut ({exc.__class__.__name__})")
    if p.returncode != 0:
        raise AutomorphismError(f"dreadnaut exited with status {p.returncode}")
    out = p.stdout
    sizes = re.findall(r"grpsize=([^;\s]+)", out)
    hashes = re.findall(r"^\[([A-Za-z0-9]+(?: [A-Za-z0-9]+)*)\]\s*$", out, re.M)
    if len(sizes) != 1 or len(hashes) != 1:
        raise AutomorphismError(
            f"cannot parse dreadnaut output (grpsize fields: {len(sizes)}, canonical hash lines: {len(hashes)})")
    aut_int = parse_group_order(sizes[0])
    canon_hash = hashes[0].strip().replace(" ", "-")
    return {"aut_size": aut_int, "aut_raw": sizes[0], "canon_hash": canon_hash}

def verify_file(path: str, n: int = 99, k: int = 14, lam: int = 1, mu: int = 2):
    adj = load_edges_99(path, n)
    res = check_srg(adj, n, k, lam, mu)
    degrees = [sum(row) for row in adj]
    deg_viol = sum(1 for d in degrees if d != k)
    lam_ok = res["lambda_histogram"].get(str(lam), 0)
    lam_tot = sum(res["lambda_histogram"].values())
    mu_ok = res["mu_histogram"].get(str(mu), 0)
    mu_tot = sum(res["mu_histogram"].values())
    pairs_ok = lam_ok + mu_ok
    pairs_tot = lam_tot + mu_tot
    caisc = (n - deg_viol) + pairs_ok
    caisc_tot = n + pairs_tot
    # Squared error over unordered pairs: sum (cn(u, v) - target(u, v))^2, where
    # target is 1 for adjacent pairs and 2 for non-adjacent pairs.
    se = 0
    for i in range(n):
        for j in range(i + 1, n):
            common = sum(1 for w in range(n) if adj[i][w] and adj[j][w])
            se += (common - (1 if adj[i][j] else 2)) ** 2
    nbrs = [set(j for j in range(n) if adj[i][j]) for i in range(n)]
    triangles = sum(1 for a in range(n) for b in nbrs[a] if b > a for c in nbrs[a] & nbrs[b] if c > b)
    # A vertex has a neighbourhood inducing 7K_2 iff it has 14 neighbours and each
    # neighbour is adjacent to exactly one other neighbour.
    k2_7 = sum(1 for v in range(n)
               if len(nbrs[v]) == 14 and all(len(nbrs[u] & nbrs[v]) == 1 for u in nbrs[v]))
    nauty = nauty_aut_and_canon(adj)
    return {
        "file": path, "n": n, "edges": res["edges"],
        "caisc": caisc, "caisc_total": caisc_tot, "caisc_pct": round(100.0 * caisc / caisc_tot, 4),
        "deg_viol": deg_viol, "pairs_ok": pairs_ok, "pairs_total": pairs_tot,
        "lam_ok": lam_ok, "lam_total": lam_tot, "mu_ok": mu_ok, "mu_total": mu_tot,
        "verifier_ok": res["ok"], "se": se, "triangles": triangles, "k2_7": k2_7,
        "aut_size": nauty["aut_size"], "canon_hash": nauty["canon_hash"],
    }

def main(argv):
    if not argv:
        print("Usage: python3 verify/verify_full99.py <graph.edges> [...]", file=sys.stderr)
        return 2
    status = 0
    for p in argv:
        try:
            print(json.dumps(verify_file(p)))
        except (ValueError, AutomorphismError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            status = 1
    return status

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
