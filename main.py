"""Fast multi-source shortest paths solver for 32 Road Networks."""

import heapq
import os
import sys
from itertools import islice

NODE_BITS = 14
NODE_MASK = (1 << NODE_BITS) - 1
INF = 1 << 58


def solve(raw: bytes) -> str:
    """Solve all test maps in raw input bytes and return formatted output lines."""
    it = map(int, raw.split())
    t_cases = next(it, None)
    if t_cases is None:
        return ""

    heappush = heapq.heappush
    heappop = heapq.heappop
    heapify = heapq.heapify
    mask = NODE_MASK
    bits = NODE_BITS
    inf = INF

    out: list[str] = []
    for _ in range(t_cases):
        n = next(it)
        m = next(it)
        s = next(it)

        adj: list[list[int]] = [[] for _ in range(n)]
        dist = [inf] * n
        pq: list[int] = []

        for h in islice(it, s):
            if dist[h] != 0:
                dist[h] = 0
                pq.append(h)
        if len(pq) > 1:
            heapify(pq)

        for u, v, w in islice(zip(it, it, it), m):
            adj[u].append((w << bits) | v)

        cnt = 0
        tot = 0
        while pq:
            item = heappop(pq)
            u = item & mask
            ds = item - u
            if ds != dist[u]:
                continue
            cnt += 1
            tot += ds
            for e in adj[u]:
                v = e & mask
                nds = ds + (e - v)
                if nds < dist[v]:
                    dist[v] = nds
                    heappush(pq, nds + v)

        out.append(f"{cnt} {tot >> bits}")

    return "\n".join(out) + "\n"


def main() -> None:
    """Process /input/*.in files to /output/*.out when present, else stdin/stdout."""
    input_dir = "/input"
    output_dir = "/output"
    if os.path.isdir(input_dir):
        in_files = sorted(
            f
            for f in os.listdir(input_dir)
            if f.endswith(".in") and os.path.isfile(os.path.join(input_dir, f))
        )
        if in_files:
            os.makedirs(output_dir, exist_ok=True)
            for fname in in_files:
                in_path = os.path.join(input_dir, fname)
                out_path = os.path.join(output_dir, fname[:-3] + ".out")
                with open(in_path, "rb") as fin:
                    raw = fin.read()
                res = solve(raw)
                with open(out_path, "wb") as fout:
                    fout.write(res.encode("ascii"))
            return

    raw = sys.stdin.buffer.read()
    if raw:
        sys.stdout.write(solve(raw))


if __name__ == "__main__":
    main()
