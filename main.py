"""Exact minimum vertex cover for batches of up to 64 small graphs.

Reads the single batch file in /input and writes one answer per graph to
the matching file in /output.  Each graph (at most 40 vertices) is held
as integer adjacency bitmasks.  The solver splits a graph into connected
components, applies the degree-one reduction (a leaf's neighbour belongs
to some minimum cover), and otherwise branches on a highest-degree
vertex v: either v is in the cover, or every neighbour of v is.  A
maximal-matching lower bound and memoisation on the remaining-vertex
mask keep the search small.
"""

import os
import sys


def solve_graph(n, adj):
    """Return the size of a minimum vertex cover of one graph."""
    full = (1 << n) - 1
    # Drop isolated vertices: they never help cover an edge.
    mask = 0
    for v in range(n):
        if adj[v]:
            mask |= 1 << v
    if not mask:
        return 0

    memo = {}

    def cover(mask):
        cached = memo.get(mask)
        if cached is not None:
            return cached
        result = search(mask)
        memo[mask] = result
        return result

    def search(mask):
        # One pass: drop isolated vertices (removing them changes no
        # other degree), note any leaf, and find a highest-degree vertex.
        best_v = -1
        best_deg = -1
        leaf_v = -1
        live = 0
        rest = mask
        while rest:
            bit = rest & -rest
            rest ^= bit
            v = bit.bit_length() - 1
            deg = (adj[v] & mask).bit_count()
            if deg:
                live |= bit
                if deg == 1:
                    leaf_v = v
                if deg > best_deg:
                    best_deg = deg
                    best_v = v
        mask = live
        if not mask:
            return 0

        if leaf_v >= 0:
            # Some minimum cover contains the leaf's only neighbour.
            neighbour = (adj[leaf_v] & mask).bit_length() - 1
            return 1 + cover(mask & ~(1 << neighbour) & ~(1 << leaf_v))

        if best_deg == 2:
            # A disjoint union of cycles (no leaves, max degree two):
            # each cycle of length L needs ceil(L / 2) vertices.
            total = 0
            seen = 0
            rest = mask
            while rest:
                bit = rest & -rest
                # Walk this component.
                comp = 0
                stack = bit
                while stack:
                    b = stack & -stack
                    stack ^= b
                    if comp & b:
                        continue
                    comp |= b
                    stack |= adj[b.bit_length() - 1] & mask & ~comp
                length = comp.bit_count()
                total += (length + 1) // 2
                seen |= comp
                rest &= ~comp
            return total

        # Split into components when the graph has fallen apart: solving
        # the pieces separately is far cheaper than branching across them.
        first = mask & -mask
        comp = 0
        stack = first
        while stack:
            b = stack & -stack
            stack ^= b
            if comp & b:
                continue
            comp |= b
            stack |= adj[b.bit_length() - 1] & mask & ~comp
        if comp != mask:
            return cover(comp) + cover(mask & ~comp)

        v = best_v
        neighbours = adj[v] & mask
        # Branch 1: v itself is in the cover.
        take_v = 1 + cover(mask & ~(1 << v))
        # Branch 2: v is out, so all of its neighbours are in.  A maximal
        # matching in what remains bounds that branch from below; skip
        # the recursion when it cannot beat branch 1.
        rest_mask = mask & ~(1 << v) & ~neighbours
        bound = best_deg
        matched = 0
        rest = rest_mask
        while rest:
            bit = rest & -rest
            rest ^= bit
            if bit & matched:
                continue
            u = bit.bit_length() - 1
            partners = adj[u] & rest_mask & ~matched
            if partners:
                matched |= bit | (partners & -partners)
                bound += 1
                if bound >= take_v:
                    return take_v
        take_neighbours = best_deg + cover(rest_mask)
        return take_v if take_v < take_neighbours else take_neighbours

    return cover(mask)


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as handle:
            data = handle.read()
    else:
        name = "stdin.in"
        data = sys.stdin.buffer.read()

    numbers = list(map(int, data.split()))
    answers = []
    if numbers:
        pos = 1
        for _ in range(numbers[0]):
            n, m = numbers[pos], numbers[pos + 1]
            pos += 2
            adj = [0] * n
            for _ in range(m):
                u, v = numbers[pos], numbers[pos + 1]
                pos += 2
                if u != v:
                    adj[u] |= 1 << v
                    adj[v] |= 1 << u
            answers.append(str(solve_graph(n, adj)))

    text = "\n".join(answers)
    if text:
        text += "\n"
    if names:
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open(os.path.join("/output", out_name), "w") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
