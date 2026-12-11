# Minimum Spanning Tree Blitz — Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/hadiba924-prog/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/hadiba924-prog/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

My entry for the [Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) bounty on make.fun: a single-file Python 3.13 solver that reads one undirected weighted graph and writes the exact total weight of its minimum spanning tree — or `-1` when the graph is not connected.

## How it works

The solver is Kruskal's algorithm, tuned so the hot path stays in fast C-level operations:

- **Fast parsing.** The whole input file is read as bytes and split once with `bytes.split()`, then converted to integers in a single `map(int, ...)` pass. No per-line I/O, no regular expressions.
- **Packed edge keys.** Each edge is packed into one Python integer, `(weight << 32) | (u << 16) | v`. Sorting the edges then means sorting plain integers, which CPython does in C — much faster than sorting tuples. The weight is unpacked only when an edge actually joins the tree.
- **Union-find with path halving and union by size.** Both `find` operations are inlined in the main loop, so component checks cost almost nothing. Loops (`u == v`) are skipped before any find.
- **Early exit.** The scan stops as soon as `n - 1` edges are taken, so dense graphs finish without looking at the heaviest edges. Two cheap shortcuts answer without parsing the edge list at all: a single vertex is always connected with total `0`, and a graph with fewer than `n - 1` edges can never be connected (`-1`).
- **Full-precision integers.** Every weight and the running total are Python integers, so answers past 2^63 (weights go up to 2^62 − 1) stay exact — no floats anywhere.

The program follows the bounty contract: it reads the graph from `/input/<id>.in` (the only file in `/input`) and writes one line — the MST total weight, or `-1` — to `/output/<id>.out`. It uses only the Python standard library and no network.

## Correctness notes

The solver is written to survive the awkward inputs the rules call out, not just the happy path:

- **Disconnected graphs** return `-1`, including a vertex that appears on no edge at all — connectivity is decided by whether `n - 1` tree edges were taken, never by counting edges alone.
- **Repeated edges** between the same pair of vertices are all considered; only the lightest one that joins two different components can enter the tree.
- **Zero-weight edges** are treated like any other edge — they are never skipped.
- **Equal weights** are fine: any minimum spanning tree has the same total weight, so tie-breaking by vertex order in the packed key cannot change the answer.

## Local benchmark

Timed on this machine (Python 3.13, single run including interpreter start-up) against the kit's public examples:

| Case | Size | Result | Time |
| --- | --- | --- | --- |
| Practice test (`p1-practice`) | 17,600 vertices, 50,600 edges | correct (matches reference) | ~125–143 ms |
| Brief examples 1–3 | small | 6, −1, 7 — all correct | < 10 ms each |
| One vertex, no edges | 1 vertex | 0 | < 10 ms |
| Loops, repeated edges, giant weights | 6 vertices, 11 edges | correct (answer past 2^63) | < 10 ms |

All 7 public examples pass, and the practice test runs in roughly a tenth of its 1.5 s cap.

## Files

- `main.py` — the solver (the entry point; run by Python 3.13 with the standard library only)
- `LICENSE` — MIT license

## Run it yourself

```bash
# put one test case in /input, then:
python3 main.py
# answer appears in /output/<id>.out
```
