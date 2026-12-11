"""Shortest Path Blitz: exact single-source shortest paths, fastest wins.

Entry for make.fun's "Shortest Path Blitz: Fastest Solver Wins" bounty.
Python 3.13, standard library only, no network.

Method
------
* Parse the whole case with one ``map(int, data.split())`` sweep.
* Group queries by source (deduplicated by pair); run Dijkstra once per
  distinct source that still has an unanswered target, stopping as soon
  as every target asked from that source is settled.  A query with
  ``s == t`` answers 0 without any search.
* Small integer weights (max edge weight <= 1024) use Dial's circular
  bucket queue, which beats a binary heap when weights are tiny (the
  many-ties shape); larger weights use ``heapq`` (the C ``_heapq``
  module).  Both are exact Dijkstra variants for non-negative weights.
* Distance / stamp / target-mark arrays are allocated once and reused
  across sources, so many-source cases never pay for fresh N-sized
  lists (or a fresh target set) per source.
* Self-loops are dropped while building adjacency (a non-negative
  self-loop can never improve a distance); parallel edges are kept.
* Exact Python integers throughout: answers may pass 2**53, so no
  float ever touches a weight or a distance.
"""

import os
import sys
from heapq import heappop, heappush


def solve(data):
    """Solve one case from raw input bytes; return the list of answers."""
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    ans = [0] * q

    if m == 0:
        # Only s == t is reachable (distance 0); everything else is -1.
        p = 3
        for i in range(q):
            ans[i] = 0 if nums[p] == nums[p + 1] else -1
            p += 2
        return ans

    adj = [[] for _ in range(n)]
    max_w = 0
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        if u != v:
            adj[u].append((v, w))
            if w > max_w:
                max_w = w

    # Group query indices by source, deduplicating (s, t) pairs.  A
    # duplicate slot holds -first-2 until the first answer is known.
    by_src = {}
    seen = {}
    for i in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        if s == t:
            ans[i] = 0
            continue
        key = s * n + t
        prev = seen.get(key)
        if prev is not None:
            ans[i] = prev
            continue
        seen[key] = -i - 2
        bucket = by_src.get(s)
        if bucket is None:
            by_src[s] = [(t, i)]
        else:
            bucket.append((t, i))

    dist = [0] * n
    stamp = [0] * n
    tmark = [0] * n
    cur = 0
    use_dial = max_w <= 1024

    for s, targets in by_src.items():
        cur += 1
        remaining = 0
        for t, _ in targets:
            if tmark[t] != cur:
                tmark[t] = cur
                remaining += 1
        dist[s] = 0
        stamp[s] = cur

        if use_dial:
            # Dial's algorithm: pending distances lie within
            # [d, d + max_w], so a circular bucket of size max_w + 1
            # never collides.  Stale bucket entries (a node later
            # improved) are skipped by the distance check.
            size = max_w + 1
            buckets = [[] for _ in range(size)]
            buckets[0].append(s)
            in_queue = 1
            d = 0
            while in_queue and remaining:
                bucket = buckets[d % size]
                while bucket:
                    u = bucket.pop()
                    in_queue -= 1
                    if stamp[u] != cur or dist[u] != d:
                        continue
                    if tmark[u] == cur:
                        tmark[u] = 0
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if stamp[v] != cur:
                            stamp[v] = cur
                            dist[v] = nd
                            buckets[nd % size].append(v)
                            in_queue += 1
                        elif nd < dist[v]:
                            dist[v] = nd
                            buckets[nd % size].append(v)
                            in_queue += 1
                d += 1
        else:
            heap = [(0, s)]
            push = heappush
            pop = heappop
            while heap and remaining:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if tmark[u] == cur:
                    tmark[u] = 0
                    remaining -= 1
                    if not remaining:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if stamp[v] != cur:
                        stamp[v] = cur
                        dist[v] = nd
                        push(heap, (nd, v))
                    elif nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd, v))

        for t, i in targets:
            ans[i] = dist[t] if stamp[t] == cur else -1

    for i in range(q):
        a = ans[i]
        if a < -1:
            ans[i] = ans[-a - 2]
    return ans


def main():
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
        with open(in_path, "rb") as fh:
            ans = solve(fh.read())
        with open(out_path, "w", encoding="ascii") as fh:
            fh.write("\n".join(map(str, ans)) + "\n")
        return
    # The grader mounts the case's input at /input and a fresh /output;
    # on the process driver those are host directories named by
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (same values in a container).
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(in_dir):
        # No mounted input (a manual run): read the case from stdin and
        # write the answers to stdout, like the listing's sample check.
        data = sys.stdin.buffer.read()
        if not data:
            raise FileNotFoundError(f"no input directory: {in_dir}")
        sys.stdout.write("\n".join(map(str, solve(data))) + "\n")
        return
    names = sorted(nm for nm in os.listdir(in_dir) if nm.endswith(".in"))
    with open(os.path.join(in_dir, names[0]), "rb") as fh:
        ans = solve(fh.read())
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, names[0][:-3] + ".out"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(map(str, ans)) + "\n")


if __name__ == "__main__":
    main()
