# Minimum Spanning Tree Blitz — Fastest Python Solver

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/yutostore-ind/mst-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/yutostore-ind/mst-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

A solver for the [Make.fun Minimum Spanning Tree Blitz bounty](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa): read one weighted undirected graph, write the total weight of its minimum spanning tree, or `-1` when the graph is not connected. One file, `main.py`, Python 3.13, standard library only, no network.

## How it works

- **File I/O as graded:** reads the graph from `/input/<id>.in` and writes the answer to `/output/<id>.out` (stdin/stdout fallback only when no `/input` file exists, for the listing's sample check).
- **Kruskal:** sort the edges by weight, then union-find with path halving and union by size, stopping as soon as `n - 1` edges are taken.
- **The parse/sort path stays in C:** one `bytes.split()`, one `map(int, ...)`, C-level slicing into three parallel lists, `zip` + Timsort — no per-edge Python parsing loop and no per-edge function calls in the hot loop.
- **Dense graphs skip the full sort:** when `m > 10 * n`, the edges are heapified once and popped lightest-first until the tree is complete — the same non-decreasing edge order a sort would give, for a fraction of the work.
- **Exact integers throughout:** weights up to `2^62 - 1` and totals past `2^63` are plain Python ints, never floats; loops and repeated edges are handled, and fewer than `n - 1` edges short-circuits to `-1`.

## Results

All 7 public examples pass byte-for-byte, output is deterministic across runs, and 1,500 random graphs match an independent Prim's-algorithm oracle exactly (plus 300 tiny graphs against exhaustive brute force).

Timings on this machine (Python 3.12, 1 CPU), solve-only CPU, best of 3:

| Test | Time | Cap |
|---|---|---|
| Practice test (17,600 vertices, 50,600 edges) | 0.088 s | 1.5 s |
| Dense, 390 vertices / 77,865 edges | 0.065 s | ~1.1 s |
| Chain, 49,800 vertices / 59,000 edges | 0.120 s | ~1.1 s |
| Star, 39,600 vertices / 58,000 edges | 0.095 s | ~1.1 s |
| Disconnected, 49,800 vertices / 59,000 edges | 0.111 s | ~1.1 s |
| Sparse max, 50,000 vertices / 100,000 edges | 0.210 s | ~1.28 s |
| Repeated weights, 27,720 vertices / 87,400 edges | 0.146 s | ~1.28 s |
