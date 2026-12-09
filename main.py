"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.

Method: one Dijkstra per distinct query source, over an adjacency of
(v, w) tuples, stopping once every target asked from that source is
settled. Two algorithm choices, picked per case:

* max edge weight <= 2 -> Dial's algorithm: circular buckets of deques,
  O(1) pops instead of heap log n (the many-ties test).
* otherwise -> binary-heap Dijkstra (heapq, C implementation).

Two distance-array strategies, picked per case:

* few sources (len(sources) * N < 1e6) -> a fresh [INF]*N per source;
  the allocation is C-speed and the relax loop needs no bookkeeping.
* many sources -> one array reset through a touched list, so a new
  source costs O(reach), not O(N).

Exact Python ints throughout (answers pass 2**53).
"""

import os
import sys
from collections import deque
from heapq import heappush, heappop

INF = 1 << 62
_FRESH_LIMIT = 1000000


def _heap_fresh(adj, queries, ans, n):
    for s, tmap in queries.items():
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        remaining = len(tmap)
        get_target = tmap.get
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            lst = get_target(u)
            if lst is not None:
                for i in lst:
                    ans[i] = d
                remaining -= 1
                if remaining == 0:
                    break
            for v, wv in adj[u]:
                nd = d + wv
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))


def _heap_touched(adj, queries, ans, n):
    dist = [INF] * n
    touched = []
    touch_append = touched.append
    for s, tmap in queries.items():
        dist[s] = 0
        touch_append(s)
        heap = [(0, s)]
        remaining = len(tmap)
        get_target = tmap.get
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            lst = get_target(u)
            if lst is not None:
                for i in lst:
                    ans[i] = d
                remaining -= 1
                if remaining == 0:
                    break
            for v, wv in adj[u]:
                nd = d + wv
                if nd < dist[v]:
                    if dist[v] == INF:
                        touch_append(v)
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for v in touched:
            dist[v] = INF
        del touched[:]


def _dial_fresh(adj, queries, ans, n, nb):
    # Dial's algorithm, max edge weight nb - 1. Buckets are circular
    # deques indexed by distance mod nb; a node popped from the bucket
    # for distance cur is final iff dist[u] == cur (older entries stale).
    buckets = [deque() for _ in range(nb)]
    for s, tmap in queries.items():
        dist = [INF] * n
        dist[s] = 0
        buckets[0].append(s)
        pending = 1
        cur = 0
        remaining = len(tmap)
        get_target = tmap.get
        while pending and remaining:
            b = buckets[cur % nb]
            while not b:
                cur += 1
                b = buckets[cur % nb]
            u = b.popleft()
            pending -= 1
            if dist[u] != cur:
                continue
            lst = get_target(u)
            if lst is not None:
                for i in lst:
                    ans[i] = cur
                remaining -= 1
                if remaining == 0:
                    break
            for v, wv in adj[u]:
                nd = cur + wv
                if nd < dist[v]:
                    dist[v] = nd
                    buckets[nd % nb].append(v)
                    pending += 1
        for b in buckets:
            b.clear()


def _dial_touched(adj, queries, ans, n, nb):
    buckets = [deque() for _ in range(nb)]
    dist = [INF] * n
    touched = []
    touch_append = touched.append
    for s, tmap in queries.items():
        dist[s] = 0
        touch_append(s)
        buckets[0].append(s)
        pending = 1
        cur = 0
        remaining = len(tmap)
        get_target = tmap.get
        while pending and remaining:
            b = buckets[cur % nb]
            while not b:
                cur += 1
                b = buckets[cur % nb]
            u = b.popleft()
            pending -= 1
            if dist[u] != cur:
                continue
            lst = get_target(u)
            if lst is not None:
                for i in lst:
                    ans[i] = cur
                remaining -= 1
                if remaining == 0:
                    break
            for v, wv in adj[u]:
                nd = cur + wv
                if nd < dist[v]:
                    if dist[v] == INF:
                        touch_append(v)
                    dist[v] = nd
                    buckets[nd % nb].append(v)
                    pending += 1
        for v in touched:
            dist[v] = INF
        del touched[:]
        for b in buckets:
            b.clear()


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    # Default -1: a query is only overwritten when its target is settled.
    ans = [-1] * q
    base = 3 + 3 * m
    if m == 0:
        # No edges: only s == t is reachable, at cost 0.
        for i in range(q):
            if nums[base] == nums[base + 1]:
                ans[i] = 0
            base += 2
        return ans
    # ---- adjacency: list of (v, w) tuples per node ----
    adj = [[] for _ in range(n)]
    maxw = 0
    idx = 3
    for _ in range(m):
        u = nums[idx]
        wt = nums[idx + 2]
        if wt > maxw:
            maxw = wt
        adj[u].append((nums[idx + 1], wt))
        idx += 3
    # ---- group queries by source: source -> {target: [query idx]} ----
    queries = {}
    for i in range(q):
        s = nums[base]
        t = nums[base + 1]
        base += 2
        d = queries.get(s)
        if d is None:
            queries[s] = {t: [i]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [i]
            else:
                lst.append(i)
    # ---- Dijkstra per distinct source ----
    fresh = len(queries) * n < _FRESH_LIMIT
    if maxw <= 2:
        if fresh:
            _dial_fresh(adj, queries, ans, n, maxw + 1)
        else:
            _dial_touched(adj, queries, ans, n, maxw + 1)
    else:
        if fresh:
            _heap_fresh(adj, queries, ans, n)
        else:
            _heap_touched(adj, queries, ans, n)
    return ans


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = "/input/" + name
            out_path = "/output/" + name[:-3] + ".out"
            break
    if in_path is None:
        # Local fallback: stdin -> stdout.
        data = sys.stdin.buffer.read()
        ans = solve(data)
        sys.stdout.write("\n".join(map(str, ans)))
        if ans:
            sys.stdout.write("\n")
        return
    with open(in_path, "rb") as f:
        data = f.read()
    ans = solve(data)
    os.makedirs("/output", exist_ok=True)
    with open(out_path, "w") as f:
        f.write("\n".join(map(str, ans)))
        if ans:
            f.write("\n")


if __name__ == "__main__":
    main()
