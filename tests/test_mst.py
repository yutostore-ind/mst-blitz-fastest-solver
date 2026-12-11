"""Test harness for mst-blitz-fastest-solver.

- oracle_prim: independent Prim's algorithm (heap) — different method
  from the entry's Kruskal, so agreement is real evidence.
- brute_force: exhaustive MST over all edge subsets (tiny graphs only).
- differential: random small graphs vs oracle_prim (>=1000 cases).
- edge cases: the mandatory list from cp-solver + brief traps.
- public examples: byte-for-byte vs examples/reference/.
- perf: max-constraint shapes mirroring the hidden tests
  (dense 390 nodes, chain 49.8k, star, disconnected, zeros/giants,
  repeated weights, loops) + practice test timing (CPU time).
Run: python3 tests/test_mst.py
"""
import heapq
import itertools
import os
import random
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import solve

KIT = os.path.expanduser(
    "~/workspace/makefun-bounties/mst-blitz-kit/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit"
)


def oracle_prim(n, edges):
    """Independent Prim (heap). Returns MST total or -1."""
    if n == 1:
        return 0
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u == v:
            continue
        adj[u].append((w, v))
        adj[v].append((w, u))
    seen = [False] * n
    seen[0] = True
    heap = [(w, v) for w, v in adj[0]]
    heapq.heapify(heap)
    total = 0
    cnt = 1
    while heap and cnt < n:
        w, v = heapq.heappop(heap)
        if seen[v]:
            continue
        seen[v] = True
        total += w
        cnt += 1
        for w2, to in adj[v]:
            if not seen[to]:
                heapq.heappush(heap, (w2, to))
    return total if cnt == n else -1


def brute_force(n, edges):
    """Exhaustive MST over all (n-1)-subsets. Tiny n only."""
    if n == 1:
        return 0
    best = None
    for combo in itertools.combinations(edges, n - 1):
        par = list(range(n))

        def find(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x

        ok = True
        tot = 0
        for u, v, w in combo:
            if u == v:
                ok = False
                break
            ru, rv = find(u), find(v)
            if ru == rv:
                ok = False
                break
            par[rv] = ru
            tot += w
        if ok:
            best = tot if best is None else min(best, tot)
    return -1 if best is None else best


def to_input(n, edges):
    lines = ["%d %d" % (n, len(edges))]
    lines += ["%d %d %d" % (u, v, w) for u, v, w in edges]
    return ("\n".join(lines) + "\n").encode()


def run_solver_bytes(data):
    return solve(data)


def test_public_examples():
    inp_dir = os.path.join(KIT, "examples", "input")
    ref_dir = os.path.join(KIT, "examples", "reference")
    ok = True
    for name in sorted(os.listdir(inp_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(inp_dir, name), "rb") as fh:
            got = run_solver_bytes(fh.read())
        with open(os.path.join(ref_dir, name[:-3] + ".out"), "rb") as fh:
            want = fh.read().decode()
        status = "OK " if got == want else "FAIL"
        if got != want:
            ok = False
        print("  [%s] %s got=%r want=%r" % (status, name, got, want))
    return ok


def test_differential(seed=12345, cases=1500):
    rnd = random.Random(seed)
    bad = 0
    for i in range(cases):
        n = rnd.randint(1, 12)
        max_e = n * (n - 1) // 2 + 4
        m = rnd.randint(0, max_e)
        edges = []
        for _ in range(m):
            u = rnd.randrange(n)
            v = rnd.randrange(n)
            w = rnd.choice([0, 1, 2, 3, rnd.randrange(0, 10**6),
                            rnd.randrange(0, 2**62)])
            edges.append((u, v, w))
        want = oracle_prim(n, edges)
        got = int(run_solver_bytes(to_input(n, edges)).strip())
        if got != want:
            bad += 1
            print("  MISMATCH case %d n=%d edges=%r want=%s got=%s"
                  % (i, n, edges, want, got))
            if bad >= 5:
                break
    print("  differential vs Prim: %d cases, %d mismatches" % (cases, bad))
    return bad == 0


def test_bruteforce(seed=999, cases=300):
    rnd = random.Random(seed)
    bad = 0
    for i in range(cases):
        n = rnd.randint(1, 7)
        m = rnd.randint(0, min(12, n * (n - 1) // 2 + 2))
        edges = [(rnd.randrange(n), rnd.randrange(n),
                  rnd.choice([0, 1, 2, rnd.randrange(0, 50)]))
                 for _ in range(m)]
        want = brute_force(n, edges)
        got = int(run_solver_bytes(to_input(n, edges)).strip())
        if got != want:
            bad += 1
            print("  BF MISMATCH case %d n=%d edges=%r want=%s got=%s"
                  % (i, n, edges, want, got))
            if bad >= 5:
                break
    print("  brute-force: %d cases, %d mismatches" % (cases, bad))
    return bad == 0


def test_edge_cases():
    cases = [
        ("single vertex", 1, [], 0),
        ("two vertices no edges", 2, [], -1),
        ("two vertices one edge", 2, [(0, 1, 5)], 5),
        ("self-loop only", 3, [(0, 0, 1), (1, 1, 2), (2, 2, 3)], -1),
        ("all zero weights", 4, [(0, 1, 0), (1, 2, 0), (2, 3, 0),
                                 (0, 3, 0)], 0),
        ("giant weights 2^62-1", 3, [(0, 1, 2**62 - 1), (1, 2, 2**62 - 1),
                                      (0, 2, 2**62 - 1)], 2 * (2**62 - 1)),
        ("answer past 2^63", 4, [(0, 1, 2**62 - 1), (1, 2, 2**62 - 1),
                                 (2, 3, 2**62 - 1)], 3 * (2**62 - 1)),
        ("duplicate edges diff weights", 3, [(0, 1, 9), (0, 1, 1),
                                             (1, 2, 9), (1, 2, 2)], 3),
        ("duplicate edges same weight", 3, [(0, 1, 5), (0, 1, 5),
                                            (1, 2, 5)], 10),
        ("disconnected isolated vertex", 4, [(0, 1, 1), (1, 2, 1)], -1),
        ("m < n-1 shortcut", 5, [(0, 1, 1), (2, 3, 1)], -1),
        ("line graph", 5, [(0, 1, 3), (1, 2, 1), (2, 3, 4), (3, 4, 2)], 10),
        ("star", 5, [(0, 1, 1), (0, 2, 2), (0, 3, 3), (0, 4, 4),
                     (1, 2, 100)], 10),
        ("float-trap weights 2^53..2^54", 3,
         [(0, 1, 2**53 + 1), (1, 2, 2**53 + 3), (0, 2, 2**53 + 2)],
         2**53 + 1 + 2**53 + 2),
    ]
    ok = True
    for name, n, edges, want in cases:
        got = int(run_solver_bytes(to_input(n, edges)).strip())
        status = "OK " if got == want else "FAIL"
        if got != want:
            ok = False
        print("  [%s] %s got=%s want=%s" % (status, name, got, want))
    return ok


def time_solve(data, reps=3):
    best = None
    for _ in range(reps):
        t0 = time.process_time()
        out = run_solver_bytes(data)
        dt = time.process_time() - t0
        best = dt if best is None else min(best, dt)
    return best, out


def gen_dense(rnd):
    n = 390
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            edges.append((u, v, rnd.randrange(0, 2**62)))
    for _ in range(2000):
        u, v = rnd.randrange(n), rnd.randrange(n)
        edges.append((u, v, rnd.randrange(0, 2**62)))
    for _ in range(10):
        edges.append((rnd.randrange(n), rnd.randrange(n),
                      rnd.randrange(0, 2**62)))
    return n, edges


def gen_chain(rnd):
    n = 49800
    order = list(range(n))
    rnd.shuffle(order)
    edges = []
    for i in range(n - 1):
        edges.append((order[i], order[i + 1], rnd.randrange(0, 2**62)))
    for _ in range(9201):
        a, b = rnd.randrange(n), rnd.randrange(n)
        edges.append((a, b, rnd.randrange(0, 2**62)))
    return n, edges


def gen_star(rnd):
    n = 39600
    edges = [(0, v, rnd.randrange(0, 2**62)) for v in range(1, n)]
    for _ in range(18480):
        a, b = rnd.randrange(1, n), rnd.randrange(1, n)
        edges.append((a, b, rnd.randrange(0, 2**62)))
    return n, edges


def gen_disconnected(rnd):
    n = 49800
    edges = []
    half = n // 2
    for _ in range(29500):
        a, b = rnd.randrange(half), rnd.randrange(half)
        edges.append((a, b, rnd.randrange(0, 10**19)))
    for _ in range(29500):
        a, b = rnd.randrange(half, n), rnd.randrange(half, n)
        edges.append((a, b, rnd.randrange(0, 10**19)))
    return n, edges


def gen_sparse_max(rnd):
    n = 50000
    edges = set()
    while len(edges) < 100000:
        a, b = rnd.randrange(n), rnd.randrange(n)
        if a != b:
            edges.add((min(a, b), max(a, b), rnd.randrange(0, 2**62)))
    return n, list(edges)


def gen_repeated_weights(rnd):
    n = 27720
    edges = []
    # random spanning tree first (connected), weights 1..3
    for v in range(1, n):
        edges.append((rnd.randrange(v), v, rnd.randint(1, 3)))
    for _ in range(87400 - (n - 1)):
        a, b = rnd.randrange(n), rnd.randrange(n)
        edges.append((a, b, rnd.randint(1, 3)))
    return n, edges


def test_perf():
    rnd = random.Random(20261211)
    shapes = [
        ("dense 390v/77.9k e", gen_dense),
        ("chain 49.8kv/59k e", gen_chain),
        ("star 39.6kv/58k e", gen_star),
        ("disconnected 49.8kv/59k e", gen_disconnected),
        ("sparse max 50kv/100k e", gen_sparse_max),
        ("repeated w 27.7kv/87.4k e", gen_repeated_weights),
    ]
    print("  perf (best of 3, CPU solve-only, this VM python %s):"
          % sys.version.split()[0])
    for name, gen in shapes:
        n, edges = gen(rnd)
        data = to_input(n, edges)
        dt, out = time_solve(data)
        # verify vs oracle on a subsample is too slow for big graphs;
        # instead verify determinism + sanity: run twice, same output.
        out2 = run_solver_bytes(data)
        det = "deterministic" if out == out2 else "NON-DETERMINISTIC!"
        print("    %-32s %6.3fs  %s  ans=%s" % (name, dt, det,
              out.strip()[:22]))
    # practice test from the kit
    with open(os.path.join(KIT, "examples", "input", "p1-practice.in"),
              "rb") as fh:
        data = fh.read()
    dt, out = time_solve(data)
    print("    %-32s %6.3fs  ans=%s (want 16852277187083699135348)"
          % ("practice 17.6kv/50.6k e", dt, out.strip()))


def main():
    all_ok = True
    print("== public examples ==")
    all_ok &= test_public_examples()
    print("== edge cases ==")
    all_ok &= test_edge_cases()
    print("== brute force (tiny) ==")
    all_ok &= test_bruteforce()
    print("== differential vs Prim ==")
    all_ok &= test_differential()
    print("== perf ==")
    test_perf()
    print("ALL OK" if all_ok else "FAILURES PRESENT")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
