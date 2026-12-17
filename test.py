"""Subprocess test runner and cross-validator for main.py and main.ts."""

import heapq
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENTRYPOINTS: list[tuple[str, list[str]]] = [
    ("main.py", [sys.executable, str(ROOT / "main.py")]),
    ("main.ts", ["node", str(ROOT / "main.ts")]),
]


def reference_solve(raw: str) -> str:
    """Simple tuple-based multi-source Dijkstra reference solver."""
    tokens = list(map(int, raw.split()))
    idx = 0
    t_cases = tokens[idx]
    idx += 1
    out: list[str] = []

    for _ in range(t_cases):
        n = tokens[idx]
        m = tokens[idx + 1]
        s = tokens[idx + 2]
        idx += 3

        hubs = tokens[idx : idx + s]
        idx += s

        adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
        for _ in range(m):
            u = tokens[idx]
            v = tokens[idx + 1]
            w = tokens[idx + 2]
            idx += 3
            adj[u].append((v, w))

        inf = 10**18
        dist = [inf] * n
        pq: list[tuple[int, int]] = []
        for h in hubs:
            if dist[h] != 0:
                dist[h] = 0
                heapq.heappush(pq, (0, h))

        while pq:
            d, u = heapq.heappop(pq)
            if d != dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))

        reachable = [d for d in dist if d < inf]
        out.append(f"{len(reachable)} {sum(reachable)}")

    return "\n".join(out)


def build_large_random_case(seed: int = 20261217) -> str:
    """Generate a reproducible N=5000, M=25000, S=10 directed graph."""
    rng = random.Random(seed)
    n, m, s = 5000, 25000, 10
    lines = ["1", f"{n} {m} {s}"]
    lines.append(" ".join(str(rng.randrange(n)) for _ in range(s)))
    for _ in range(m):
        u = rng.randrange(n)
        v = rng.randrange(n)
        w = rng.randrange(1_000_001)
        lines.append(f"{u} {v} {w}")
    return "\n".join(lines) + "\n"


def build_test_cases() -> list[tuple[str, str, str]]:
    """Return list of (name, input_text, expected_output) test cases."""
    official_in = (
        "1\n"
        "5 6 2\n"
        "0 3\n"
        "0 1 4\n"
        "1 2 2\n"
        "3 2 1\n"
        "2 4 5\n"
        "0 4 10\n"
        "3 1 10\n"
    )
    single_node_in = "1\n1 0 1\n0\n"
    unreachable_in = (
        "1\n"
        "6 3 2\n"
        "0 4\n"
        "0 1 7\n"
        "1 2 3\n"
        "4 4 2\n"
    )
    zero_weight_in = (
        "1\n"
        "5 6 1\n"
        "0\n"
        "0 1 0\n"
        "1 2 0\n"
        "2 3 0\n"
        "0 3 5\n"
        "3 4 0\n"
        "4 2 0\n"
    )
    batch_t3_in = (
        "3\n"
        "4 4 2\n"
        "1 1\n"
        "1 2 1000000\n"
        "1 2 500000\n"
        "2 3 1000000\n"
        "0 1 1\n"
        "3 0 1\n"
        "2\n"
        "5 7 2\n"
        "0 4\n"
        "0 1 0\n"
        "1 2 100\n"
        "4 2 50\n"
        "2 3 25\n"
        "3 1 10\n"
        "4 0 30\n"
        "1 4 0\n"
    )
    large_in = build_large_random_case()

    raw_cases: list[tuple[str, str, str | None]] = [
        ("official_sample", official_in, "5 11"),
        ("single_node_no_roads", single_node_in, "1 0"),
        ("unreachable_nodes", unreachable_in, "4 17"),
        ("zero_weight_edges", zero_weight_in, "5 0"),
        ("batch_t3", batch_t3_in, None),
        ("large_random_5000_25000", large_in, None),
    ]

    cases: list[tuple[str, str, str]] = []
    for name, inp, explicit_expected in raw_cases:
        ref_out = reference_solve(inp)
        if explicit_expected is not None and ref_out != explicit_expected:
            raise AssertionError(
                f"Reference mismatch on {name}: got {ref_out!r}, expected {explicit_expected!r}"
            )
        cases.append((name, inp, ref_out))
    return cases


def run_entrypoint(cmd: list[str], inp: str) -> tuple[int, str, str, float]:
    """Run an entrypoint via subprocess and return (returncode, stdout, stderr, elapsed_s)."""
    t0 = time.perf_counter()
    proc = subprocess.run(
        cmd,
        input=inp.encode("ascii"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    elapsed = time.perf_counter() - t0
    return (
        proc.returncode,
        proc.stdout.decode("utf-8", errors="replace"),
        proc.stderr.decode("utf-8", errors="replace"),
        elapsed,
    )


def main() -> int:
    """Execute all test cases against all entrypoints and report pass counts and timings."""
    cases = build_test_cases()
    total_checks = 0
    passed_checks = 0
    failed = False

    for ep_name, cmd in ENTRYPOINTS:
        ep_passed = 0
        ep_total = len(cases)
        ep_time = 0.0
        print(f"=== Testing {ep_name} ===")

        for case_name, inp, expected in cases:
            total_checks += 1
            rc, stdout, stderr, elapsed = run_entrypoint(cmd, inp)
            ep_time += elapsed
            actual = stdout.strip()

            if rc == 0 and actual == expected:
                passed_checks += 1
                ep_passed += 1
                print(f"  [PASS] {case_name} ({elapsed * 1000:.2f} ms)")
            else:
                failed = True
                print(f"  [FAIL] {case_name} ({elapsed * 1000:.2f} ms)")
                print(f"    returncode: {rc}")
                if stderr:
                    print(f"    stderr: {stderr.strip()}")
                print(f"    expected: {expected!r}")
                print(f"    actual:   {actual!r}")

        print(
            f"Summary {ep_name}: {ep_passed}/{ep_total} passed, "
            f"total time {ep_time * 1000:.2f} ms\n"
        )

    print(f"Overall: {passed_checks}/{total_checks} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
