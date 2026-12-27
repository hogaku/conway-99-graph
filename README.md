# conway-99-graph

[![CAISc Score](https://img.shields.io/badge/CAISc-3%2C811%20%2F%204%2C950-blue.svg)](#result)
[![|Aut(G)|](https://img.shields.io/badge/%7CAut(G)%7C-1-orange.svg)](#result)
[![Verify](https://github.com/hogaku/conway-99-graph/actions/workflows/verify.yml/badge.svg)](https://github.com/hogaku/conway-99-graph/actions/workflows/verify.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-green.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25694853.svg)](https://doi.org/10.5281/zenodo.25694853)

**3,811 / 4,950 on the Conway 99-graph partial-score benchmark (`|Aut| = 1`), above the 3,795 / 4,950 score reported by Thakkar & Severini.**

Conway's 99-graph problem asks whether a strongly regular graph `srg(99, 14, 1, 2)` exists. **The problem remains open, and this repository does not solve it.** It concerns the `CAISc` partial-score benchmark used by Thakkar & Severini, where a 99-vertex graph scores

~~~
(99 - number of vertices whose degree is not 14) + (number of vertex pairs with the correct common-neighbour count)
~~~

out of `99 + 4,851 = 4,950`. Adjacent pairs should have exactly 1 common neighbour (`lambda = 1`), non-adjacent pairs exactly 2 (`mu = 2`). A score of 4,950 is exactly a Conway 99-graph.

## Result

| | Thakkar & Severini, [arXiv:2608.11211v3](https://arxiv.org/abs/2608.11211v3) (Nov 2026), Table 1 and §3 | This repository (Dec 2026) |
| --- | ---: | ---: |
| Best reported partial score | 3,795 / 4,950 (76.67%) | **3,811 / 4,950 (76.99%)** |
| `\|Aut(G)\|` of that graph | not stated in Table 1 | **1** |
| `Z/11` graph | 3,795 / 4,950 | 3,795 / 4,950 (`\|Aut\| = 11`) |

As of December 28, 2026, 3,811 is the highest verified partial score we are aware of for this benchmark. It exceeds the reported 3,795 by **+16**, and the 3,699 `|Aut| = 1` score attributed to Adrien Bouchet in Section 3 of the same paper by **+112**. These are comparisons with scores reported in the literature, not a claim of an officially certified leaderboard standing.

### What is claimed, and what is not

- **Claimed.** [`results/aut1_3811.edges`](results/aut1_3811.edges) is a 99-vertex graph with CAISc partial score **3,811 / 4,950 (76.9899%)**, `deg_viol = 0`, 693 edges, `lam_ok = 330 / 693`, `mu_ok = 3,382 / 4,158`, and `|Aut(G)| = 1` (canonical hash `N4628139-69cf4efa-75fa3648`, a `dreadnaut` fingerprint computed with nauty 2.9000 `dreadnaut` using the commands `c x z q`). It is a strict local optimum for single degree-preserving 2-switches.
- **Claimed.** [`results/z11_3795.edges`](results/z11_3795.edges) is a `Z/11`-invariant graph with score **3,795 / 4,950 (76.6667%)** and `|Aut(G)| = 11`, matching the reported `Z/11` score.
- **Not claimed.** Conway's 99-graph problem is not solved. The 3,811 graph leaves **1,139** constraints unsatisfied. It has 385 triangles, while a true solution has 231, and no vertex whose neighbourhood induces `7K_2`, while a true solution has this at every vertex. Known automorphism-group restrictions for a hypothetical Conway 99-graph do not exclude the trivial group (Cesarz & Woldar), but `|Aut(G)| = 1` is not evidence of closeness to a solution. The 76.99% figure is a constraint-satisfaction rate, not "76.99% solved".

| Quantity | `aut1_3811` | True `srg(99, 14, 1, 2)` |
| --- | ---: | ---: |
| CAISc score | 3,811 / 4,950 (76.99%) | 4,950 / 4,950 |
| Unsatisfied constraints | 1,139 | 0 |
| `deg_viol` | 0 | 0 |
| `lam_ok` | 330 / 693 (47.62%) | 693 / 693 |
| `mu_ok` | 3,382 / 4,158 (81.34%) | 4,158 / 4,158 |
| Triangles | 385 | 231 |
| Vertices whose neighbourhood induces `7K_2` | 0 | 99 |

## Verify in ~10–15 seconds

Requirements: Python 3 (standard library only), a C++20 compiler (`g++` or `clang++`), and bash, plus `sha256sum` or `shasum`. `|Aut(G)|` and the canonical hash are checked with `dreadnaut` (nauty), taken from `CONWAY_DREADNAUT` if set, otherwise from `PATH`. If `dreadnaut` is not available they are skipped with an explicit message and every score is still computed; set `CONWAY_REQUIRE_NAUTY=1` to make `dreadnaut` mandatory. If `CONWAY_DREADNAUT` names a missing program, or `dreadnaut` fails or prints output that cannot be parsed, verification fails.

Tested locally with Python 3.9.6, bash 3.2.57, Apple clang 21.0.0 and nauty 2.9000 `dreadnaut`. The canonical hashes are `dreadnaut` fingerprints (commands `c x z q`) and may differ between nauty versions; the SHA-256 digests below identify the files themselves.

Edge-list format: one edge per line, exactly two integer endpoints `u v` with `0 <= u, v < 99` and `u != v`; blank lines are ignored. The verifiers reject self-loops, out-of-range endpoints, lines with any other number of tokens, duplicate edges (including reversed duplicates), and missing files.

~~~
./verify/check.sh
~~~

This checks `SHA256SUMS`, re-scores all six graphs with [`verify/verify_full99.py`](verify/verify_full99.py), checks the tunnel and the quadratic formula with [`verify/verify_quadratic.py`](verify/verify_quadratic.py), and compiles and runs [`verify/exact_2switch_enum.cpp`](verify/exact_2switch_enum.cpp). It ends with `ALL CHECKS PASSED`.

To score one graph directly:

~~~
python3 verify/verify_full99.py results/aut1_3811.edges
~~~

Expected output (with `dreadnaut` available):

~~~
{"file": "results/aut1_3811.edges", "n": 99, "edges": 693, "caisc": 3811, "caisc_total": 4950, "caisc_pct": 76.9899, "deg_viol": 0, "pairs_ok": 3712, "pairs_total": 4851, "lam_ok": 330, "lam_total": 693, "mu_ok": 3382, "mu_total": 4158, "verifier_ok": false, "aut_size": 1, "canon_hash": "N4628139-69cf4efa-75fa3648"}
~~~

`verifier_ok` is `false` because the graph is not strongly regular; this is expected for every graph here.

| File | CAISc / 4950 | `lam_ok` | `mu_ok` | `deg_viol` | `\|Aut(G)\|` | SHA-256 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [`results/z11_3795.edges`](results/z11_3795.edges) | 3,795 | 330 | 3,366 | 0 | 11 | `201d2941696ebae334f0ba1cc9db404a880bc312369ffdaec80fd9bc686f26c4` |
| [`results/tunnel/tunnel_3783.edges`](results/tunnel/tunnel_3783.edges) | 3,783 | 330 | 3,354 | 0 | 1 | `3f31e0fd0e064c297101b5a4bc79a16c54c0b486a2b716439aaedcad857c2066` |
| [`results/tunnel/tunnel_3791.edges`](results/tunnel/tunnel_3791.edges) | 3,791 | 330 | 3,362 | 0 | 1 | `c52bb6a2d4e572f79832d1f876ed52320be8749f9f88c69d893c3525bdc2b956` |
| [`results/tunnel/tunnel_3799.edges`](results/tunnel/tunnel_3799.edges) | 3,799 | 330 | 3,370 | 0 | 1 | `b63a4d930e018fd96e5b60e313fbafa66afa3761e871cbdf4203a83d27da5bb3` |
| [`results/tunnel/tunnel_3805.edges`](results/tunnel/tunnel_3805.edges) | 3,805 | 330 | 3,376 | 0 | 1 | `8d31e56ecd875d112a060ab85e00a9f5f095b7e84ac645d85782f207855af814` |
| [`results/aut1_3811.edges`](results/aut1_3811.edges) | 3,811 | 330 | 3,382 | 0 | 1 | `aa0a288014e8b64e3746b0b32775f5b771c0e6ac7e91a63dc25ff8656163cb71` |

The whole gain from 3,795 to 3,811 is in the `mu` condition (`mu_ok` 3,366 to 3,382); `lam_ok` stays at 330.

## The symmetry-breaking tunnel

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

## Search environment

- **Reported discovery time**: Dec 28, 2026, 01:00 JST (Dec 27, 2026, 16:00 UTC)
- **Hardware**: Single consumer GPU (NVIDIA GeForce RTX 3070 Ti, 8 GB VRAM) running custom CUDA kernels, followed by exact 2-switch neighbourhood analysis on CPU.
- **Verification**: The search engine and discovery logs are not included in this repository. The included CPU verifiers check the graph scores, tunnel, quadratic formula and single-switch neighbourhoods from the edge lists with `./verify/check.sh` (no GPU required). Automorphism orders and canonical hashes are checked when `dreadnaut` is available, and always in CI.

## Layout

- `results/`: the 3,811 graph, the `Z/11` 3,795 graph, and the four intermediate tunnel graphs
- `verify/`: independent score checker, tunnel and quadratic checker, exhaustive 2-switch enumerator, and `check.sh`
- `SHA256SUMS`: checksums of every file under `results/`

## References

- Aalok Thakkar and Simone Severini, *A Forced-Structure Reduction and Verifiable Bounds for Conway's 99-Graph*, arXiv:2608.11211v3 (November 2026). https://arxiv.org/abs/2608.11211v3. Table 1 reports 76.67%. Section 3 gives the exact score of 3,795 / 4,950 and reports Adrien Bouchet's 3,699 / 4,950 graph with trivial automorphism group.
- Patrick G. Cesarz and Andrew J. Woldar, *On the automorphism group of a putative Conway 99-graph*, arXiv:2308.02978. https://arxiv.org/abs/2308.02978
- Ali Keramatipour, *Approaching the Conway-99 problem using SAT solvers*, arXiv:2604.23037. https://arxiv.org/abs/2604.23037
- CAISc 2026, *Conway's 99-Graph*, verifiable-problems benchmark. https://caisc2026.github.io/verifiable-problems/?problem=conways-99-graph
- J. H. Conway, *Five $1,000 Problems (Update 2017)*, OEIS Wiki. https://oeis.org/A248380/a248380.pdf

## License

MIT. See [LICENSE](LICENSE). Citation metadata is in [CITATION.cff](CITATION.cff).
