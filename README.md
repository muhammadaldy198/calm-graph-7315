# Minimum Vertex Cover: Fast Exact Graph Kernel

Entry for the make.fun bounty [Minimum Vertex Cover: Fast Exact Graph Kernel](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd).

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/muhammadaldy198/calm-graph-7315/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/muhammadaldy198/calm-graph-7315/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Run: `python3 -P -s main.py` reads the single batch in `/input/<id>.in` and writes
`/output/<id>.out`, one minimum cover size per line. Python 3.13 stdlib only.

## How it works

The answer is `N - alpha(G)`, where `alpha(G)` is the size of a maximum independent set.

- **Parse**: each edge line `u v` is looked up in a table of the 1560 possible lines and
  OR-ed into a 40x40 bit matrix at C speed. Repeated edges and either orientation fold away.
- **Kernel**: degree-0 and degree-1 vertices, and degree-2 vertices whose neighbours are
  adjacent, are always taken. Then the graph splits into connected components.
- **Bipartite components** (trees, grids, crowns, cubes, even cycles) are solved by
  Konig's theorem: `alpha = |C| - maximum matching` (augmenting paths on bitmasks).
- **Other components** use a bitset branch and bound for maximum independent set
  (max clique of the complement). The bound is a greedy partition into cliques of G.

## Tests

`python3 test_entry.py` runs `main.py` on temp input/output dirs (the environment
variables `MVC_INPUT_DIR` / `MVC_OUTPUT_DIR` override the default `/input` and `/output`
for tests only).

## License

MIT, see [LICENSE](LICENSE).
