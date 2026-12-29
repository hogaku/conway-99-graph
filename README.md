# conway-99-graph

[![CAISc Score](https://img.shields.io/badge/CAISc-3%2C960%20%2F%204%2C950-blue.svg)](#result)
[![|Aut(G)|](https://img.shields.io/badge/%7CAut(G)%7C-44-orange.svg)](#result)
[![Verify](https://github.com/hogaku/conway-99-graph/actions/workflows/verify.yml/badge.svg)](https://github.com/hogaku/conway-99-graph/actions/workflows/verify.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-green.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25694852.svg)](https://doi.org/10.5281/zenodo.25694852)

**Verified 99-vertex witnesses for the CAISc partial-score benchmark, and an exact optimality result for 3,960 / 4,950 inside the constant-`d*` complementary-circulant `Z/11` `K_{4,5}` family. These scores are not records; see [Baselines and status](#baselines-and-status).**

Conway's 99-graph problem asks whether a strongly regular graph `srg(99, 14, 1, 2)` exists. **The problem remains open, and this repository does not solve it.** It concerns the `CAISc` partial-score benchmark used by Thakkar & Severini, where a 99-vertex graph scores

~~~
(99 - number of vertices whose degree is not 14) + (number of vertex pairs with the correct common-neighbour count)
~~~

out of `99 + 4,851 = 4,950`. Adjacent pairs should have exactly 1 common neighbour (`lambda = 1`), non-adjacent pairs exactly 2 (`mu = 2`). A score of 4,950 is exactly a Conway 99-graph.

## Baselines and status

**The scores in this repository are not records, and they are not claimed to be the best known scores for this benchmark, including among 14-regular graphs.** Earlier versions of this README compared them with the 3,795 / 4,950 graph of Thakkar & Severini and described 3,960 as the highest verified partial score we were aware of. Those comparisons and that description are withdrawn.

Two simple rook graphs give the following baselines. In a rook graph the vertices are the cells of a grid, and two distinct cells are adjacent exactly when they share a row or a column.

| Baseline | CAISc / 4,950 | Degree-14 vertices | `lam_ok` | `mu_ok` |
| --- | ---: | ---: | ---: | ---: |
| 9 x 11 rook graph | 3,960 (80.00%) | 0 | 0 | 3,960 |
| 10 x 10 rook graph with one vertex deleted | 3,888 (78.55%) | 0 | 0 | 3,888 |
| `results/z11_k45_3960.edges` (this repository) | 3,960 (80.00%) | 99 | 539 | 3,322 |

- The 9 x 11 rook graph scores exactly **3,960 / 4,950**, the same as the highest score among the witnesses here. It has no vertex of degree 14 and does not resemble an `srg(99, 14, 1, 2)`.
- The 10 x 10 rook graph with one vertex deleted scores **3,888 / 4,950**. Thakkar & Severini state this in Section 2.1 of [arXiv:2608.11211v3](https://arxiv.org/abs/2608.11211v3) and note that it is above every graph reported in their paper. The v1.0.0 score of 3,811 is below 3,888.

[`verify/rook_baselines.py`](verify/rook_baselines.py) builds both rook graphs and scores them with [`verify/verify_full99.py`](verify/verify_full99.py). It is run by `./verify/check.sh`.

The witnesses that are invariant under a group of order 11 (`z11_k45_3960`, `z11_3795`) have an automorphism of order 11. Thakkar & Severini state that a graph with an automorphism of order 11 cannot be an `srg(99, 14, 1, 2)` (Sections 3 and 4, citing Behbahani and Lam). These witnesses are therefore not candidates for the solution.

What this repository does contain is a set of verified witnesses, with their scores, automorphism orders and canonical hashes, and an exact optimality result inside one specific symmetric family: within the 50 constant-`d*` complementary-circulant `Z/11` `K_{4,5}` families, no graph scores more than 3,960. Conway's 99-graph problem remains open.

## Result

| | Thakkar & Severini, [arXiv:2608.11211v3](https://arxiv.org/abs/2608.11211v3) (Nov 2026), Table 1 and §3 | This repository, v1.0.0 | This repository, v1.1.0 |
| --- | ---: | ---: | ---: |
| Score of the `Z/11` graph reported in the paper | 3,795 / 4,950 (76.67%) | 3,811 / 4,950 (76.99%) | **3,960 / 4,950 (80.00%)** |
| `\|Aut(G)\|` of that graph | not stated in Table 1 | 1 | **44** |
| Score of a graph with `\|Aut(G)\| = 1` reported in the paper | 3,699 / 4,950 (Bouchet, §3) | 3,811 / 4,950 | **3,924 / 4,950 (79.27%)** |
| `Z/11` graph | 3,795 / 4,950 | 3,795 / 4,950 (`\|Aut\| = 11`) | 3,960 / 4,950 (`\|Aut\| = 44`) |

Version 1.1.0 adds three witnesses. [`results/z11_k45_3960.edges`](results/z11_k45_3960.edges) scores **3,960 / 4,950**, which is 149 more than the 3,811 graph of v1.0.0. This is a comparison between graphs in this repository only; it is not a record (see [Baselines and status](#baselines-and-status)). [`results/aut1_3924.edges`](results/aut1_3924.edges) scores **3,924 / 4,950** with `|Aut(G)| = 1`, which is 113 more than the v1.0.0 graph with trivial automorphism group. [`results/z3xz3_3ij_se2322.edges`](results/z3xz3_3ij_se2322.edges) scores only 3,393 / 4,950, but it has the smallest squared error `SE = 2,322` among the graphs here. None of these scores is a record or a best known score.

### What is claimed, and what is not

- **Claimed.** [`results/z11_k45_3960.edges`](results/z11_k45_3960.edges) is a 99-vertex graph with CAISc partial score **3,960 / 4,950 (80.0000%)**, `deg_viol = 0`, 693 edges, `lam_ok = 539 / 693`, `mu_ok = 3,322 / 4,158`, `SE = 4,334`, 374 triangles, and `|Aut(G)| = 44` (canonical hash `N45c7042a-72ff29d7-6f36755b`, a `dreadnaut` fingerprint computed with nauty 2.9000 `dreadnaut` using the commands `c x z q`). It is invariant under a cyclic group of order 11 and belongs to the constant-`d*` complementary-circulant `Z/11` `K_{4,5}` family defined below. Within that family it is optimal: no graph in the family scores more than 3,960. It is also a strict local optimum for single degree-preserving 2-switches.
- **Claimed.** [`results/aut1_3924.edges`](results/aut1_3924.edges) is a 99-vertex graph with CAISc partial score **3,924 / 4,950 (79.2727%)**, `deg_viol = 0`, `lam_ok = 535 / 693`, `mu_ok = 3,290 / 4,158`, `SE = 4,378`, 376 triangles, and `|Aut(G)| = 1` (canonical hash `N7e180014-328c9ab7-436c396f`). It is obtained from the 3,960 graph by one 2-switch, which removes (13, 78), (82, 87) and adds (13, 82), (78, 87).
- **Claimed.** [`results/z3xz3_3ij_se2322.edges`](results/z3xz3_3ij_se2322.edges) is a 99-vertex graph with CAISc partial score **3,393 / 4,950 (68.5455%)**, `deg_viol = 0`, `lam_ok = 558 / 693`, `mu_ok = 2,736 / 4,158`, `SE = 2,322`, 246 triangles, 9 vertices whose neighbourhood induces `7K_2`, and `|Aut(G)| = 9` (canonical hash `N7220b738-1f199f37-337d02dc`).
- **Claimed (v1.0.0).** [`results/aut1_3811.edges`](results/aut1_3811.edges) is a 99-vertex graph with CAISc partial score **3,811 / 4,950 (76.9899%)**, `deg_viol = 0`, 693 edges, `lam_ok = 330 / 693`, `mu_ok = 3,382 / 4,158`, and `|Aut(G)| = 1` (canonical hash `N4628139-69cf4efa-75fa3648`). It is a strict local optimum for single degree-preserving 2-switches.
- **Claimed (v1.0.0).** [`results/z11_3795.edges`](results/z11_3795.edges) is a `Z/11`-invariant graph with score **3,795 / 4,950 (76.6667%)** and `|Aut(G)| = 11`, matching the reported `Z/11` score.
- **Not claimed.** Conway's 99-graph problem is not solved. The 3,960 graph leaves **990** constraints unsatisfied. It has 374 triangles, while a true solution has 231, and no vertex whose neighbourhood induces `7K_2`, while a true solution has this at every vertex. The optimality statement below covers only the constant-`d*` complementary-circulant `Z/11` `K_{4,5}` family, not all 99-vertex graphs, and not the same family with a shift difference `d` that varies from block to block. `|Aut(G)| = 44` or `|Aut(G)| = 1` is not evidence of closeness to a solution. The percentage figures are constraint-satisfaction rates, not fractions of the problem solved.

| Quantity | `z11_k45_3960` | `aut1_3924` | `aut1_3811` | `z3xz3_3ij_se2322` | True `srg(99, 14, 1, 2)` |
| --- | ---: | ---: | ---: | ---: | ---: |
| CAISc score | 3,960 / 4,950 (80.00%) | 3,924 / 4,950 (79.27%) | 3,811 / 4,950 (76.99%) | 3,393 / 4,950 (68.55%) | 4,950 / 4,950 |
| Unsatisfied constraints | 990 | 1,026 | 1,139 | 1,557 | 0 |
| `deg_viol` | 0 | 0 | 0 | 0 | 0 |
| `lam_ok` | 539 / 693 (77.78%) | 535 / 693 (77.20%) | 330 / 693 (47.62%) | 558 / 693 (80.52%) | 693 / 693 |
| `mu_ok` | 3,322 / 4,158 (79.89%) | 3,290 / 4,158 (79.12%) | 3,382 / 4,158 (81.34%) | 2,736 / 4,158 (65.80%) | 4,158 / 4,158 |
| `SE` | 4,334 | 4,378 | 2,840 | 2,322 | 0 |
| Triangles | 374 | 376 | 385 | 246 | 231 |
| Vertices whose neighbourhood induces `7K_2` | 0 | 0 | 0 | 9 | 99 |
| `\|Aut(G)\|` | 44 | 1 | 1 | 9 | |

`SE` is the squared error `sum (cn(u, v) - t(u, v))^2` over unordered vertex pairs, where `cn(u, v)` is the number of common neighbours and `t(u, v)` is 1 if `u` and `v` are adjacent and 2 otherwise. A high CAISc score and a low `SE` do not go together here: the 3,960 graph has a much larger `SE` than the 3,811 graph.

## Verify in ~10–15 seconds

Requirements: Python 3 (standard library only), a C++20 compiler (`g++` or `clang++`), and bash, plus `sha256sum` or `shasum`. `|Aut(G)|` and the canonical hash are checked with `dreadnaut` (nauty), taken from `CONWAY_DREADNAUT` if set, otherwise from `PATH`. If `dreadnaut` is not available they are skipped with an explicit message and every score is still computed; set `CONWAY_REQUIRE_NAUTY=1` to make `dreadnaut` mandatory. If `CONWAY_DREADNAUT` names a missing program, or `dreadnaut` fails or prints output that cannot be parsed, verification fails.

Tested locally with Python 3.9.6, bash 3.2.57, Apple clang 21.0.0 and nauty 2.9000 `dreadnaut`. The canonical hashes are `dreadnaut` fingerprints (commands `c x z q`) and may differ between nauty versions; the SHA-256 digests below identify the files themselves.

Edge-list format: one edge per line, exactly two integer endpoints `u v` with `0 <= u, v < 99` and `u != v`; blank lines are ignored. The verifiers reject self-loops, out-of-range endpoints, lines with any other number of tokens, duplicate edges (including reversed duplicates), and missing files.

~~~
./verify/check.sh
~~~

This checks `SHA256SUMS`, re-scores all nine graphs with [`verify/verify_full99.py`](verify/verify_full99.py) (including `SE`, the triangle count and the `7K_2` count), checks the tunnel and the quadratic formula with [`verify/verify_quadratic.py`](verify/verify_quadratic.py), compiles and runs [`verify/exact_2switch_enum.cpp`](verify/exact_2switch_enum.cpp), runs [`verify/verify_z11_k45_optimality.py`](verify/verify_z11_k45_optimality.py), and scores the two rook-graph baselines with [`verify/rook_baselines.py`](verify/rook_baselines.py). It ends with `ALL CHECKS PASSED`.

To score one graph directly:

~~~
python3 verify/verify_full99.py results/aut1_3811.edges
~~~

Expected output (with `dreadnaut` available):

~~~
{"file": "results/aut1_3811.edges", "n": 99, "edges": 693, "caisc": 3811, "caisc_total": 4950, "caisc_pct": 76.9899, "deg_viol": 0, "pairs_ok": 3712, "pairs_total": 4851, "lam_ok": 330, "lam_total": 693, "mu_ok": 3382, "mu_total": 4158, "verifier_ok": false, "se": 2840, "triangles": 385, "k2_7": 0, "aut_size": 1, "canon_hash": "N4628139-69cf4efa-75fa3648"}
~~~

`verifier_ok` is `false` because the graph is not strongly regular; this is expected for every graph here.

| File | CAISc / 4950 | `lam_ok` | `mu_ok` | `SE` | triangles | `7K_2` | `deg_viol` | `\|Aut(G)\|` | SHA-256 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [`results/z11_k45_3960.edges`](results/z11_k45_3960.edges) | 3,960 | 539 | 3,322 | 4,334 | 374 | 0 | 0 | 44 | `cd6b349fbcda618284d3d9d194e17340b5a058e2386ca4ef9a15687dd00d1f65` |
| [`results/aut1_3924.edges`](results/aut1_3924.edges) | 3,924 | 535 | 3,290 | 4,378 | 376 | 0 | 0 | 1 | `9e71bd3ef3235013773fe42d7c228aa1b9c0a0f55d8a03f143d293f7ee2a0773` |
| [`results/aut1_3811.edges`](results/aut1_3811.edges) | 3,811 | 330 | 3,382 | 2,840 | 385 | 0 | 0 | 1 | `aa0a288014e8b64e3746b0b32775f5b771c0e6ac7e91a63dc25ff8656163cb71` |
| [`results/tunnel/tunnel_3805.edges`](results/tunnel/tunnel_3805.edges) | 3,805 | 330 | 3,376 | 2,852 | 385 | 0 | 0 | 1 | `8d31e56ecd875d112a060ab85e00a9f5f095b7e84ac645d85782f207855af814` |
| [`results/tunnel/tunnel_3799.edges`](results/tunnel/tunnel_3799.edges) | 3,799 | 330 | 3,370 | 2,864 | 385 | 0 | 0 | 1 | `b63a4d930e018fd96e5b60e313fbafa66afa3761e871cbdf4203a83d27da5bb3` |
| [`results/z11_3795.edges`](results/z11_3795.edges) | 3,795 | 330 | 3,366 | 2,860 | 385 | 0 | 0 | 11 | `201d2941696ebae334f0ba1cc9db404a880bc312369ffdaec80fd9bc686f26c4` |
| [`results/tunnel/tunnel_3791.edges`](results/tunnel/tunnel_3791.edges) | 3,791 | 330 | 3,362 | 2,876 | 385 | 0 | 0 | 1 | `c52bb6a2d4e572f79832d1f876ed52320be8749f9f88c69d893c3525bdc2b956` |
| [`results/tunnel/tunnel_3783.edges`](results/tunnel/tunnel_3783.edges) | 3,783 | 330 | 3,354 | 2,888 | 385 | 0 | 0 | 1 | `3f31e0fd0e064c297101b5a4bc79a16c54c0b486a2b716439aaedcad857c2066` |
| [`results/z3xz3_3ij_se2322.edges`](results/z3xz3_3ij_se2322.edges) | 3,393 | 558 | 2,736 | 2,322 | 246 | 9 | 0 | 9 | `acda844dcb574be947eb53808cb5fc7d80eecb64b4eeba02abfab84459d731c0` |

The whole gain from 3,795 to 3,811 is in the `mu` condition (`mu_ok` 3,366 to 3,382); `lam_ok` stays at 330.

## The constant-d* complementary-circulant Z/11 K_{4,5} family

Label the vertices `11o + x` with orbit `o` in `0..8` and `x` in `Z/11`. Orbits `0..3` form part `A` and orbits `4..8` form part `B`.

- Each `A` orbit is the circulant graph with connection set `D_A`, a symmetric 4-subset of `Z/11 \ {0}`. Each `B` orbit is the circulant with the complementary set `D_B = (Z/11 \ {0}) \ D_A`, which has 6 elements.
- There are no edges between two distinct `A` orbits, and none between two distinct `B` orbits.
- Orbit `a` in `A` and orbit `b` in `B` are joined by the two shifts `{T[a][b], T[a][b] + d*} mod 11`, where `d*` in `{1, ..., 5}` is the same for every pair `(a, b)`.

Every such graph is 14-regular: a vertex in `A` has degree `4 + 5 * 2 = 14`, and a vertex in `B` has degree `6 + 4 * 2 = 14`. There are 10 choices of `D_A` and 5 choices of `d*`, so 50 families `(D_A, d*)`, and each has a `4 x 5` shift matrix `T`.

For every `T`, all 2,420 pairs with one vertex in `A` and one in `B` satisfy the common-neighbour condition. The pairs inside a single orbit also contribute a number of satisfied constraints that depends only on `(D_A, d*)`. Counted in `Z/11`-orbits of vertex pairs, this constant contribution is at most **233**, and 233 is reached exactly for the 10 families obtained from `(D_A = {+-1, +-2}, d* in {1, 4})` by multiplying by a unit of `Z/11`. Since `d*` is a unit, the substitution `T -> (d*)^-1 T` reduces the remaining `A-A` and `B-B` contribution, for every `d*`, to the case `d* = 1`. In that case CP-SAT proves that the `A-A` and `B-B` pairs satisfy at most **118** orbits of pair constraints (`A-A`: 54, `B-B`: 64). Therefore every graph in the family satisfies

~~~
CAISc <= 99 + 11 * (233 + 118) = 3,960.
~~~

The 3,960 witness has `D_A = {+-1, +-2}` and `d* = 4`, and attains this bound.

[`verify/verify_z11_k45_optimality.py`](verify/verify_z11_k45_optimality.py) checks the constant contribution for all 50 families by direct scoring, checks the difference formula and the rescaling on random shift matrices, checks that the witness belongs to the family and scores 3,960, and runs the CP-SAT proof. The CP-SAT step needs OR-Tools (`python3 -m pip install ortools`), which is optional: without it the other checks still run and the CP-SAT step is reported as skipped. Pass `--require-cpsat`, or set `CONWAY_REQUIRE_CPSAT=1`, to make OR-Tools mandatory. The proof takes a few minutes.

~~~
python3 verify/verify_z11_k45_optimality.py results/z11_k45_3960.edges --require-cpsat
~~~

This bounds only this family with constant `d*`. It does not bound the benchmark over all 99-vertex graphs.

## Why g = 11

Consider a group of order `g`, where `g` divides 99, acting freely on the 99 vertices, so there are `O = 99/g` orbits. Suppose the orbits are split into parts `A` and `B`, the orbits in `A` (resp. `B`) are circulants with symmetric connection sets `D_A` (resp. `D_B`) that are complementary, `D_A` and `D_B` disjoint with union `Z/g \ {0}`, there are no edges between distinct orbits inside `A` or inside `B`, and every edge between an `A` orbit and a `B` orbit uses exactly two shifts. Let `r_A` be the number of `B` orbits joined to an `A` orbit, and `r_B` the number of `A` orbits joined to a `B` orbit. Complementarity and degree 14 give `r_A + r_B = 14 - (g - 1)/2`, and counting the cross blocks gives `|A| r_A = |B| r_B`, with `|A| + |B| = O`, `r_A <= |B|` and `r_B <= |A|`.

Enumerating the nonnegative integer solutions for every divisor `g` of 99 leaves solutions only for `g = 11`, where `r_A + r_B = 9 = O`, and every solution there joins every `A` orbit to every `B` orbit. They are `K_{2,7}`, `K_{3,6}`, `K_{4,5}`, `K_{5,4}`, `K_{6,3}` and `K_{7,2}`, up to swapping the two parts. For `g = 3` and `g = 9` there is no integer solution, and for `g = 33` and `g = 99` the required sum `r_A + r_B` is negative. This concerns only designs of this complementary-circulant form.

## The symmetry-breaking tunnel (v1.0.0)

A degree-preserving 2-switch replaces two vertex-disjoint edges `(a, b)`, `(c, d)` by `(a, d)`, `(c, b)` or by `(a, c)`, `(d, b)`, when the new edges are absent.

From the `Z/11` graph at 3,795, five 2-switches first lose 12 points and then climb to 3,811:

~~~
3,795 (|Aut| = 11, Z/11)
  --[2-switch, -12]--> 3,783 (|Aut| = 1)
  --[2-switch, +8 ]--> 3,791 (|Aut| = 1)
  --[2-switch, +8 ]--> 3,799 (|Aut| = 1)
  --[2-switch, +6 ]--> 3,805 (|Aut| = 1)
  --[2-switch, +6 ]--> 3,811 (|Aut| = 1)
~~~

| Step | Removed edges | Added edges | CAISc | File |
| ---: | --- | --- | ---: | --- |
| 0 | | | 3,795 | `results/z11_3795.edges` |
| 1 | (67,97), (79,95) | (67,95), (79,97) | 3,783 | `results/tunnel/tunnel_3783.edges` |
| 2 | (76,95), (77,93) | (76,93), (77,95) | 3,791 | `results/tunnel/tunnel_3791.edges` |
| 3 | (74,93), (86,91) | (74,91), (86,93) | 3,799 | `results/tunnel/tunnel_3799.edges` |
| 4 | (72,91), (84,89) | (72,89), (84,91) | 3,805 | `results/tunnel/tunnel_3805.edges` |
| 5 | (70,89), (82,98) | (70,98), (82,89) | 3,811 | `results/aut1_3811.edges` |

The intermediate graphs were not kept when the tunnel was found. They were reconstructed afterwards from the edge difference of the two endpoints and checked against the scores recorded at discovery. The endpoint difference has 10 edges on each side, and one 2-switch removes at most 2 edges of the start graph, so with labels fixed at least 5 moves are needed. The path above is therefore shortest for these fixed labels; it is one of several shortest labelled paths with this score sequence. Of the 120 orderings of the five selected translates, 16 reproduce the score sequence 3,783, 3,791, 3,799, 3,805, 3,811.

**The first drop is unavoidable.** The 3,795 graph has 350,702 legal 2-switches. Its best neighbour scores 3,783, reached by 11 moves, and no neighbour improves or ties 3,795.

### Quadratic description of the 11 cyclic translates

Label vertices as `11i + x` with `0 <= i < 9` and `0 <= x < 11`. The `Z/11` graph at 3,795 is invariant under `sigma: 11i + x -> 11i + ((x + 1) mod 11)`. Applying `sigma^t` to the first move gives 11 translates, `t in Z/11`. They touch disjoint sets of edges, so any subset of them can be applied, in any order.

Let `S` be the set of applied shifts and `P_d(S) = |{x in S : x + d mod 11 in S}|`. Scoring all `2^11 = 2,048` subsets directly gives

~~~
F(S) = 3795 - 12|S| - 8 P_1(S) + 20 P_2(S) - 2 P_5(S)
~~~

and the formula agrees with the direct score for every subset. Within this family the maximum is **3,811**, attained exactly at the 11 cyclic translates of `S = {0, 3, 5, 7, 9}` (including shift zero), and the 3,811 graph is the 3,795 graph with one of these subsets applied.

| `\|S\|` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best CAISc | 3,795 | 3,783 | 3,791 | 3,799 | 3,805 | **3,811** | 3,809 | 3,799 | 3,789 | 3,777 | 3,765 | 3,773 |

The formula describes only this 11-move family. It says nothing about the full 2-switch neighbourhood. `verify/verify_quadratic.py` checks all of the statements in this section.

## Local optimality of 3,811

The 3,811 graph has **350,692** legal 2-switches. None improves the score and none ties it; the best neighbour scores **3,809**, attained by exactly 2 moves. So 3,811 is a strict 1-step 2-switch local optimum. `verify/exact_2switch_enum.cpp` enumerates all of them and re-scores every neighbour from scratch as a cross-check:

~~~
TMPD="$(mktemp -d)"
g++ -O3 -std=c++20 verify/exact_2switch_enum.cpp -o "$TMPD/exact_2switch_enum"
"$TMPD/exact_2switch_enum" results/aut1_3811.edges
~~~

This certifies local optimality only for single 2-switches. It is not a proof of global optimality on the benchmark.

The same enumerator shows that the 3,960 graph has **351,439** legal 2-switches, none of which improves or ties the score; the best neighbour scores **3,924**, attained by 88 moves. So 3,960 is also a strict 1-step 2-switch local optimum. The 3,924 graph is one of those 88 neighbours.

## Search environment

- **Reported discovery time**: 3,811 graph, Dec 28, 2026, 01:00 JST (Dec 27, 2026, 16:00 UTC); 3,960 graph, Dec 28, 2026, 18:25 JST (09:25 UTC)
- **Hardware**: The v1.0.0 graph was found with a single consumer GPU (NVIDIA GeForce RTX 3070 Ti, 8 GB VRAM) running custom CUDA kernels, followed by exact 2-switch neighbourhood analysis on CPU. The v1.1.0 witnesses and the optimality check were verified on CPU.
- **Verification**: The search engine and discovery logs are not included in this repository. The included CPU verifiers check the graph scores, tunnel, quadratic formula, single-switch neighbourhoods and the `Z/11` `K_{4,5}` family bounds from the edge lists with `./verify/check.sh` (no GPU required). Automorphism orders and canonical hashes are checked when `dreadnaut` is available, and always in CI.

## Layout

- `results/`: the 3,960, 3,924, 3,811 and 3,393 graphs, the `Z/11` 3,795 graph, and the four intermediate tunnel graphs
- `verify/`: separately implemented score checker, tunnel and quadratic checker, exhaustive 2-switch enumerator, `Z/11` `K_{4,5}` optimality checker, rook-graph baseline scorer, and `check.sh`
- `SHA256SUMS`: checksums of every file under `results/`

## References

- Aalok Thakkar and Simone Severini, *A Forced-Structure Reduction and Verifiable Bounds for Conway's 99-Graph*, arXiv:2608.11211v3 (November 2026). https://arxiv.org/abs/2608.11211v3. Table 1 reports 76.67%. Section 2.1 gives the 3,888 / 4,950 score of the 10 x 10 rook graph with one vertex deleted. Section 3 gives the exact score of 3,795 / 4,950 and reports Adrien Bouchet's 3,699 / 4,950 graph with trivial automorphism group.
- Patrick G. Cesarz and Andrew J. Woldar, *On the automorphism group of a putative Conway 99-graph*, arXiv:2308.02978. https://arxiv.org/abs/2308.02978
- Ali Keramatipour, *Approaching the Conway-99 problem using SAT solvers*, arXiv:2604.23037. https://arxiv.org/abs/2604.23037
- CAISc 2026, *Conway's 99-Graph*, verifiable-problems benchmark. https://caisc2026.github.io/verifiable-problems/?problem=conways-99-graph
- J. H. Conway, *Five $1,000 Problems (Update 2017)*, OEIS Wiki. https://oeis.org/A248380/a248380.pdf

## Versions and DOI

- Concept DOI (all versions): [10.5281/zenodo.25694852](https://doi.org/10.5281/zenodo.25694852)
- Version v1.0.0 DOI: [10.5281/zenodo.25694853](https://doi.org/10.5281/zenodo.25694853)
- Version v1.1.0 DOI: [10.5281/zenodo.25720847](https://doi.org/10.5281/zenodo.25720847)
- Version v1.1.1 DOI: [10.5281/zenodo.25744611](https://doi.org/10.5281/zenodo.25744611)

## License

MIT. See [LICENSE](LICENSE). Citation metadata is in [CITATION.cff](CITATION.cff).
