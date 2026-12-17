# 32 Road Networks: Fastest Python Shortest Paths

## Approach

Both `main.py` (Python 3) and `main.ts` (Node.js TypeScript) solve each map using multi-source Dijkstra from all `S` starting hubs initialized at distance `0` simultaneously, terminating once the priority queue is empty:

- **Python (`main.py`)**:
  - Bulk-parses whitespace-separated integers lazily with `map(int, raw.split())` and `itertools.islice(zip(it, it, it), m)` to avoid allocating a large token-integer list.
  - Packs adjacency entries `(w << 14) | v` and shifted distances `(d << 14) | u` into single Python `int`s (since `N <= 5000 < 2^14`), avoiding tuple allocations and tuple comparisons in `heapq` while keeping shifted distances exact in Python arbitrary-precision `int`s.
  - Accumulates reachable node count and shifted distance sum directly when nodes are settled (`ds == dist[u]`).
- **TypeScript (`main.ts`)**:
  - Uses a custom `IntScanner` directly over the raw `Buffer` to avoid string splitting allocations.
  - Represents the directed graph in Compressed Sparse Row (CSR) layout with `Int32Array` and runs multi-source Dijkstra with a typed-array binary `MinHeap` (`Float64Array` for distances up to `5e9 < Number.MAX_SAFE_INTEGER`, `Int32Array` for nodes).
- **I/O handling**:
  - Processes every `/input/<id>.in` into `/output/<id>.out` when `/input` contains `.in` files; otherwise reads from `stdin` and writes to `stdout`.

## Standard-Library-Only Note

- `main.py` uses only Python 3 standard library modules: `heapq`, `os`, `sys`, and `itertools`.
- `main.ts` uses only Node.js built-in modules: `node:fs` and `node:path`, with erasable TypeScript annotations compatible with Node 22+ native type stripping.

## Local Test Summary

Executed `python3 test.py` (subprocess cross-validation against a reference tuple-based multi-source Dijkstra):

- `main.py`: `6/6` passed (`official_sample`, `single_node_no_roads`, `unreachable_nodes`, `zero_weight_edges`, `batch_t3`, `large_random_5000_25000`), `large_random_5000_25000` completed in `69.10 ms` (total `228.72 ms`).
- `main.ts`: `6/6` passed across the same 6 test cases, `large_random_5000_25000` completed in `162.93 ms` (total `1013.84 ms`).
- Overall: `12/12` checks passed with exit code `0`.
