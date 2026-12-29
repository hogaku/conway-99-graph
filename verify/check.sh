#!/usr/bin/env bash
# Verify the published graph witnesses and computational claims. Run from anywhere: ./verify/check.sh
#
# |Aut(G)| and the canonical hash are checked with dreadnaut (nauty), taken from
# CONWAY_DREADNAUT if set, otherwise from PATH. If dreadnaut is absent they are
# skipped with an explicit message, unless CONWAY_REQUIRE_NAUTY=1. If dreadnaut is
# named by CONWAY_DREADNAUT but missing, or fails, or prints unparsable output,
# this script fails.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

fail() { echo "FAIL: $*" >&2; exit 1; }

echo "== 1. SHA256SUMS =="
listed="$(awk '{print $2}' SHA256SUMS | LC_ALL=C sort)"
actual="$(find results -type f | LC_ALL=C sort)"
if [ "$listed" != "$actual" ]; then
  echo "listed in SHA256SUMS:" >&2; echo "$listed" >&2
  echo "files under results/:" >&2; echo "$actual" >&2
  fail "SHA256SUMS does not cover exactly the files under results/"
fi
echo "  PASS  SHA256SUMS lists exactly the $(echo "$actual" | wc -l | tr -d ' ') files under results/"
if command -v sha256sum >/dev/null 2>&1; then
  sha256sum -c SHA256SUMS
elif command -v shasum >/dev/null 2>&1; then
  shasum -a 256 -c SHA256SUMS
else
  fail "neither sha256sum nor shasum found"
fi

echo
echo "== 2. Independent scores, SE, triangles, 7K_2 and automorphisms (verify_full99.py) =="
python3 - <<'PY'
import json, os, subprocess, sys

sys.path.insert(0, "verify")
import verify_full99 as vf

expected = {
    "results/z11_k45_3960.edges": dict(caisc=3960, caisc_pct=80.0, lam_ok=539, mu_ok=3322, se=4334, triangles=374, k2_7=0),
    "results/aut1_3924.edges": dict(caisc=3924, caisc_pct=79.2727, lam_ok=535, mu_ok=3290, se=4378, triangles=376, k2_7=0),
    "results/aut1_3811.edges": dict(caisc=3811, caisc_pct=76.9899, mu_ok=3382, se=2840, triangles=385, k2_7=0),
    "results/z11_3795.edges": dict(caisc=3795, caisc_pct=76.6667, mu_ok=3366, se=2860, triangles=385, k2_7=0),
    "results/tunnel/tunnel_3783.edges": dict(caisc=3783, mu_ok=3354, se=2888, triangles=385, k2_7=0),
    "results/tunnel/tunnel_3791.edges": dict(caisc=3791, mu_ok=3362, se=2876, triangles=385, k2_7=0),
    "results/tunnel/tunnel_3799.edges": dict(caisc=3799, mu_ok=3370, se=2864, triangles=385, k2_7=0),
    "results/tunnel/tunnel_3805.edges": dict(caisc=3805, mu_ok=3376, se=2852, triangles=385, k2_7=0),
    "results/z3xz3_3ij_se2322.edges": dict(caisc=3393, caisc_pct=68.5455, lam_ok=558, mu_ok=2736, se=2322, triangles=246, k2_7=9),
}
structural = dict(n=99, edges=693, deg_viol=0, caisc_total=4950, pairs_total=4851,
                  lam_ok=330, lam_total=693, mu_total=4158, verifier_ok=False)
aut_expected = {
    "results/z11_k45_3960.edges": (44, "N45c7042a-72ff29d7-6f36755b"),
    "results/aut1_3924.edges": (1, "N7e180014-328c9ab7-436c396f"),
    "results/aut1_3811.edges": (1, "N4628139-69cf4efa-75fa3648"),
    "results/z11_3795.edges": (11, "N36bfcedc-7c9b2caa-509aed8d"),
    "results/tunnel/tunnel_3783.edges": (1, "N347f7030-609b78e3-2ce41ffd"),
    "results/tunnel/tunnel_3791.edges": (1, "N78f5df04-56214dc8-58757e4f"),
    "results/tunnel/tunnel_3799.edges": (1, "N77ca0616-62f409ed-6f5a0d26"),
    "results/tunnel/tunnel_3805.edges": (1, "N2f01c27e-380a0c8d-1e970e77"),
    "results/z3xz3_3ij_se2322.edges": (9, "N7220b738-1f199f37-337d02dc"),
}
require_nauty = os.environ.get("CONWAY_REQUIRE_NAUTY") == "1"
bad = 0
skipped = 0
for path, want in expected.items():
    proc = subprocess.run([sys.executable, "verify/verify_full99.py", path], capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"  FAIL  {path}: verify_full99.py exited with status {proc.returncode}")
        if proc.stderr.strip():
            print("        " + proc.stderr.strip().replace("\n", "\n        "))
        bad += 1
        continue
    got = json.loads(proc.stdout)
    want_all = dict(structural)
    want_all.update(want)
    errs = [f"{k}: got {got.get(k)}, expected {v}" for k, v in want_all.items() if got.get(k) != v]
    if got.get("pairs_ok") != got.get("lam_ok", 0) + got.get("mu_ok", 0):
        errs.append(f"pairs_ok={got.get('pairs_ok')} != lam_ok + mu_ok = {got.get('lam_ok', 0) + got.get('mu_ok', 0)}")
    if got.get("caisc") != (got.get("n", 0) - got.get("deg_viol", 0)) + got.get("pairs_ok", 0):
        errs.append("caisc != (n - deg_viol) + pairs_ok")
    if got.get("aut_size") is not None:
        wa, wh = aut_expected[path]
        if got.get("aut_size") != wa:
            errs.append(f"aut_size: got {got.get('aut_size')}, expected {wa}")
        if got.get("canon_hash") != wh:
            errs.append(f"canon_hash: got {got.get('canon_hash')}, expected {wh}")
        aut = f"|Aut|={got.get('aut_size')} hash={got.get('canon_hash')}"
    else:
        skipped += 1
        if require_nauty:
            errs.append("required automorphism verification unavailable (CONWAY_REQUIRE_NAUTY=1)")
        aut = "|Aut|=SKIPPED (dreadnaut unavailable)"
    status = "PASS" if not errs else "FAIL"
    bad += bool(errs)
    print(f"  {status}  {path}: n={got['n']} CAISc={got['caisc']}/{got['caisc_total']} ({got['caisc_pct']}%) deg_viol={got['deg_viol']} edges={got['edges']} lam_ok={got['lam_ok']} mu_ok={got['mu_ok']} pairs_ok={got['pairs_ok']} SE={got.get('se')} triangles={got.get('triangles')} 7K2={got.get('k2_7')} {aut}")
    for e in errs:
        print("        " + e)

if skipped and not bad:
    print(f"  NOTE  |Aut(G)| and canonical hashes were NOT checked for {skipped} graph(s) because dreadnaut is unavailable")
sys.exit(1 if bad else 0)
PY

echo
echo "== 3. Tunnel and quadratic formula (verify_quadratic.py) =="
python3 verify/verify_quadratic.py

echo
echo "== 4. Exhaustive 1-step 2-switch enumeration (exact_2switch_enum.cpp) =="
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
CXX="${CXX:-g++}"
"$CXX" -O3 -std=c++20 verify/exact_2switch_enum.cpp -o "$TMP/exact_2switch_enum"

expect_line() {  # expect_line <file> <exact line> <message>
  grep -Fxq -- "$2" "$1" || fail "$3"
}

"$TMP/exact_2switch_enum" results/aut1_3811.edges | tee "$TMP/enum.txt"
expect_line "$TMP/enum.txt" "Loaded results/aut1_3811.edges CAISc=3811/4950 (unsat=1139, edges=693, deg_viol=0)" "3811 score not confirmed by enumerator"
expect_line "$TMP/enum.txt" "legal 2-switches: 350692" "expected 350692 legal 2-switches"
expect_line "$TMP/enum.txt" "min_dU=2 (best 1-step neighbour CAISc=3809, reached by 2 moves)" "unexpected 3811 neighbourhood"
expect_line "$TMP/enum.txt" "improving moves (dU<0): 0 | tied moves (dU=0): 0" "expected no improving or tied neighbour"
expect_line "$TMP/enum.txt" "delta cross-check mismatches: 0" "delta cross-check mismatch"
expect_line "$TMP/enum.txt" "strict 1-step 2-switch local optimum: yes" "expected strict local optimum"
echo "  PASS  3,811 is a strict 1-step 2-switch local optimum (350,692 legal moves, best neighbour 3,809, reached by 2 moves)"

"$TMP/exact_2switch_enum" results/z11_3795.edges > "$TMP/enum2.txt"
cat "$TMP/enum2.txt"
expect_line "$TMP/enum2.txt" "Loaded results/z11_3795.edges CAISc=3795/4950 (unsat=1155, edges=693, deg_viol=0)" "3795 score not confirmed by enumerator"
expect_line "$TMP/enum2.txt" "legal 2-switches: 350702" "expected 350702 legal 2-switches of the 3795 graph"
expect_line "$TMP/enum2.txt" "min_dU=12 (best 1-step neighbour CAISc=3783, reached by 11 moves)" "unexpected 3795 neighbourhood"
expect_line "$TMP/enum2.txt" "improving moves (dU<0): 0 | tied moves (dU=0): 0" "expected no improving or tied neighbour of the 3795 graph"
expect_line "$TMP/enum2.txt" "delta cross-check mismatches: 0" "delta cross-check mismatch"
echo "  PASS  every first 2-switch from 3,795 loses at least 12 (350,702 legal moves, best neighbour 3,783)"

"$TMP/exact_2switch_enum" results/z11_k45_3960.edges > "$TMP/enum3.txt"
cat "$TMP/enum3.txt"
expect_line "$TMP/enum3.txt" "Loaded results/z11_k45_3960.edges CAISc=3960/4950 (unsat=990, edges=693, deg_viol=0)" "3960 score not confirmed by enumerator"
expect_line "$TMP/enum3.txt" "legal 2-switches: 351439" "expected 351439 legal 2-switches of the 3960 graph"
expect_line "$TMP/enum3.txt" "min_dU=36 (best 1-step neighbour CAISc=3924, reached by 88 moves)" "unexpected 3960 neighbourhood"
expect_line "$TMP/enum3.txt" "improving moves (dU<0): 0 | tied moves (dU=0): 0" "expected no improving or tied neighbour of the 3960 graph"
expect_line "$TMP/enum3.txt" "delta cross-check mismatches: 0" "delta cross-check mismatch"
expect_line "$TMP/enum3.txt" "strict 1-step 2-switch local optimum: yes" "expected strict local optimum of the 3960 graph"
echo "  PASS  3,960 is a strict 1-step 2-switch local optimum (351,439 legal moves, best neighbour 3,924, reached by 88 moves)"

python3 - <<'PY'
import sys
sys.path.insert(0, "verify")
import verify_full99 as vf

def edges(path):
    with open(path, encoding="ascii") as f:
        return set(vf.parse_edge_lines(f.read().splitlines(), path, 99))

a = edges("results/z11_k45_3960.edges")
b = edges("results/aut1_3924.edges")
removed, added = sorted(a - b), sorted(b - a)
ok = removed == [(13, 78), (82, 87)] and added == [(13, 82), (78, 87)]
verts = sorted({v for e in removed + added for v in e})
switch = ok and verts == [13, 78, 82, 87] and not ({(13, 82), (78, 87)} & a) and {(13, 78), (82, 87)} <= a
print(("  PASS  " if switch else "  FAIL  ") + f"results/aut1_3924.edges is the 3,960 graph after one 2-switch: removed {removed}, added {added}")
sys.exit(0 if switch else 1)
PY

echo
echo "== 5. Z/11 K_{4,5} constant-d* exact optimality (verify_z11_k45_optimality.py) =="
# The CP-SAT step needs OR-Tools, which is optional. Without OR-Tools the
# combinatorial checks still run and the CP-SAT step is reported as skipped,
# unless CONWAY_REQUIRE_CPSAT=1.
python3 verify/verify_z11_k45_optimality.py results/z11_k45_3960.edges

echo
echo "== 6. Rook-graph baselines (rook_baselines.py) =="
# Two simple rook graphs scored with verify_full99.py: the 9 x 11 rook graph
# (3,960) and the 10 x 10 rook graph with one vertex deleted (3,888).
python3 verify/rook_baselines.py

echo
echo "ALL CHECKS PASSED"
