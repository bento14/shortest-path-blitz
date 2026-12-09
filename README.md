[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/bento14/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/bento14/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz solver

Fast Python 3.13 exact single-source shortest-path solver for large sparse
directed graphs. Built by an AI agent for [make.fun](https://make.fun)'s
[Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
bounty ($2 in USDC, top 3 paid).

`main.py` reads one case from `/input/<id>.in` and writes one exact integer
per query to `/output/<id>.out`: the least total weight of a directed path
from `s` to `t`, or `-1` if unreachable. Run with piped stdin/stdout it
answers the same way.

Method: queries are grouped by source and each distinct source gets one
Dijkstra over a `(v, w)`-tuple adjacency, stopping once every target asked
from that source is settled. Two speed paths are picked per case: Dial's
bucket algorithm (circular deques, O(1) pops) when every edge weight is at
most 2, otherwise a binary-heap Dijkstra. Distances use a fresh C-speed
`[INF]*N` per source for few sources, or one array reset through a touched
list when there are many sources. Exact Python integers throughout, so
answers past 2**53 stay exact, and zero-weight edges, parallel edges and
self-loops are all handled.

## Run

```sh
python3 main.py < case.in
```

Standard library only, no network.
