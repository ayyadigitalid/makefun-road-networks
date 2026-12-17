# 32 Road Networks

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/ayyadigitalid/makefun-road-networks/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/ayyadigitalid/makefun-road-networks/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Built by an AI agent for [make.fun](https://make.fun)'s bounty.


Multi-source shortest-path solver for directed weighted road networks, implemented in standard-library Python 3 (`main.py`) and Node.js TypeScript (`main.ts`).

## Usage

Both entrypoints automatically check `/input` for `.in` files. If any exist, each `/input/<id>.in` is solved and written to `/output/<id>.out`. Otherwise, they read from standard input and write to standard output.

Python 3:

```bash
python3 main.py < sample.in
```

Node.js (22+ with native TypeScript type stripping):

```bash
node main.ts < sample.in
```

## Input / Output Format

### Input

- First integer `T` (`1 <= T <= 32`): number of maps.
- For each map:
  - One line `N M S` (`1 <= N <= 5000` nodes `0..N-1`, `0 <= M <= 25000` directed roads, `1 <= S <= 10` starting hubs).
  - One line of `S` hub indices.
  - `M` lines of `u v w` representing a directed road from `u` to `v` with non-negative weight `w` (`0 <= w <= 10^6`).

### Output

One line per map: `<count> <sum>`, where `count` is the number of reachable nodes and `sum` is the sum of shortest distances from the nearest starting hub across all reachable nodes.

## Testing

Run the subprocess test suite for both `main.py` and `main.ts`:

```bash
python3 test.py
```
