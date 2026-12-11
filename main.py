"""Minimum Spanning Tree Blitz solver for the Make.fun bounty.

Reads one graph from /input/<id>.in and writes the total weight of a
minimum spanning tree (or -1 when the graph is not connected) to
/output/<id>.out. Falls back to stdin -> stdout when no /input file
exists (the listing's sample check).

Method: Kruskal. Sort the edges by weight, then union-find with path
halving and union by size, stopping as soon as n-1 edges are taken.
The whole parse/sort path stays in C: one bytes.split(), one map(int),
C-level slicing into three parallel lists, zip + Timsort -- no
per-edge Python parsing loop and no per-edge function calls in the
hot loop. On dense graphs (far more edges than a tree needs) the
full sort is replaced by a heapify + pop-until-done, which is the
same non-decreasing edge order for a fraction of the work. Weights
are exact Python ints (up to 2^62 - 1, totals past 2^63), never floats.
"""

import os
import sys


def _heap_iter(heap, pop):
    """Yield edges from a heapified list, lightest first."""
    while heap:
        yield pop(heap)


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    if n == 1:
        return "0\n"
    if m < n - 1:
        # Fewer edges than a spanning tree needs: cannot be connected.
        return "-1\n"
    # Edges as (weight, u, v). The three slices are C-level; zip is
    # C-level too, so building the edge list costs no Python loop.
    edges = list(zip(nums[4::3], nums[2::3], nums[3::3]))
    if m > 10 * n:
        # Dense graph: far more edges than a tree needs, so a heap
        # pays off -- heapify once (C) and pop only until n-1 edges
        # are taken, instead of a full sort. Heap order on the same
        # (weight, u, v) tuples is the same non-decreasing order a
        # sort would give, so the MST total is identical.
        import heapq
        heapq.heapify(edges)
        pop = heapq.heappop
        edge_source = _heap_iter(edges, pop)
    else:
        edges.sort()
        edge_source = edges
    parent = list(range(n))
    size = [1] * n
    par = parent
    sz = size
    total = 0
    taken = 0
    need = n - 1
    for w, u, v in edge_source:
        if u == v:
            continue  # loop: never in a spanning tree
        # find(u) with path halving, inlined (no call overhead)
        while par[u] != u:
            par[u] = par[par[u]]
            u = par[u]
        ru = u
        # find(v) with path halving, inlined
        while par[v] != v:
            par[v] = par[par[v]]
            v = par[v]
        if ru != v:
            if sz[ru] < sz[v]:
                ru, v = v, ru
            par[v] = ru
            sz[ru] += sz[v]
            total += w
            taken += 1
            if taken == need:
                break
    return ("%d\n" % total) if taken == need else "-1\n"


def main():
    in_dir = "/input"
    in_name = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is not None:
        with open(os.path.join(in_dir, in_name), "rb") as fh:
            data = fh.read()
        result = solve(data)
        out_dir = "/output"
        os.makedirs(out_dir, exist_ok=True)
        out_name = in_name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "wb") as fh:
            fh.write(result.encode())
    else:
        # Fallback for the listing's sample check: stdin -> stdout.
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
