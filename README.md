# shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/hananggakusuma88-source/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/hananggakusuma88-source/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz — Fastest Exact Solver

Entry for the make.fun bounty **“Shortest Path Blitz: Fastest Solver Wins”**
(`u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`).

`main.py` answers single-source shortest-path queries on a large sparse
directed graph with non-negative integer weights — exactly, and as fast as
pure Python 3.13 (standard library only, no network) can. Among entries
that pass every hidden test, the least CPU time wins.

## Input / output (grading mode)

The grader runs `python3 main.py` once per test case. The program reads the
case's only file in `/input` (`/input/<id>.in`, also honored via the
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` environment variables on the
process driver) and writes its answers to `/output/<id>.out` — one integer
per line, in input order.

Input format:

```text
N M Q
u v w        (M lines: directed edge u -> v of weight w)
s t          (Q lines: query)
```

- `1 ≤ N ≤ 25,000`, `0 ≤ M ≤ 60,000`, `1 ≤ Q ≤ 50,000`
- `0 ≤ w ≤ 10^12`; self-loops, parallel edges and weight-0 edges allowed
- Each answer is the exact least total weight from `s` to `t`, or `-1`
  when `t` is unreachable; `s == t` answers `0`

With no mounted `/input` (a manual run), the program reads the same case
from stdin and writes the answers to stdout:

```sh
python3 main.py < sample.in
```

## Method

- **One parse sweep** — the whole case is read with a single
  `map(int, data.split())`; adjacency is built in the same pass over the
  flat integer list. Self-loops are dropped (a non-negative self-loop can
  never improve a distance); parallel edges are kept.
- **One Dijkstra per distinct source** — queries are grouped by source
  and deduplicated by pair (the repeated-pairs shape asks 50,000 queries
  over a handful of pairs), `s == t` answers 0 with no search, and each
  search stops the moment every target asked from that source is settled
  instead of sweeping the source's whole reach.
- **Queue matched to the weights** — when the largest edge weight is at
  most 1024, Dial's circular bucket queue (pending distances lie within
  `[d, d + max_w]`, so `max_w + 1` buckets never collide) beats a binary
  heap on the many-ties shape; larger weights use `heapq`'s C module.
  Both are exact Dijkstra variants for non-negative weights.
- **No per-source allocation** — distance, stamp and target-mark arrays
  are allocated once and reused across sources, so the many-sources shape
  (hundreds of small searches) never pays for fresh N-sized lists.
- **Exact integers** — answers can pass 2^53 (up to ~10^16), so no float
  ever touches a weight or a distance.

## Local results (this machine, Python 3.13)

Kit grade-local on the public examples: **all 4 cases pass**
(`ex1-brief`, `ex2-edges`, `ex3-single`, `p1-practice`).

Hidden-test-shaped synthetic runs (solve only, interpreter start excluded;
each hidden test's cap is 0.6–1.65 s wall on the grader, Python start
included):

| Shape | Time |
| --- | --- |
| Random sparse, 15,000 nodes / 30,000 edges, 2 sources | ~78 ms |
| Long chain, 20,000 nodes, weights ~10^11–10^12, 3 sources | ~100 ms |
| Wide fan-out hub, 21,003 nodes / 52k edges, 2 sources | ~147 ms |
| Repeated pairs, 50,000 queries over 25 pairs | ~91 ms |
| Many ties, weights 0–2, 12,345 nodes / 35k edges | ~67 ms |
| Road grid, ~12,000 crossings, weights 1–1,000 + highways | ~53 ms |
| Many sources, 150 small graphs, ~291 sources | ~64 ms |
| No edges, 1,000 nodes / 603 queries | ~0.2 ms |
| Public practice test (13,003 nodes / 27,207 edges) | ~78 ms |

Correctness was also checked against an independent textbook Dijkstra on
600 random small graphs (self-loops, parallel edges, weight-0 edges and
cycles, duplicate queries, `s == t`, weights up to 10^12, unreachable
targets) — all answers match.

## Files

- `main.py` — the whole solver (the entry point the grader runs)
- `README.md` — this file
- `LICENSE` — MIT

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=hananggakusuma88-source&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
