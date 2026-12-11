"""Minimum spanning tree solver.

Reads one undirected weighted graph from /input/<id>.in and writes the
exact total weight of its minimum spanning tree (or -1 when the graph is
not connected) to /output/<id>.out.

Method: Kruskal's algorithm. Each edge is packed into one integer key,
``(weight << 32) | (u << 16) | v`` (vertices fit in 16 bits since
n <= 50000), so sorting the edges means sorting plain integers in C,
which beats sorting tuples; the weight is only unpacked when an edge
actually joins the tree. Edges are scanned lightest first; an edge
joins the tree when its ends lie in different components. Components
are tracked with a union-find structure using path halving and union
by size, both inlined in the main loop so the hot path stays in plain
local-variable operations. All weights are Python integers, so totals
above 2**63 stay exact. The scan stops as soon as n - 1 edges are
taken, which ends dense graphs early.

Fast paths: a single vertex is always connected with total 0, and a
graph with fewer than n - 1 edges can never be connected, so both
answers are written without parsing the edge list at all.
"""

import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def main():
    names = os.listdir(INPUT_DIR)
    name = names[0]
    in_path = INPUT_DIR + "/" + name
    out_path = OUTPUT_DIR + "/" + name.rsplit(".", 1)[0] + ".out"

    with open(in_path, "rb") as f:
        data = f.read()

    tokens = data.split()
    n = int(tokens[0])
    m = int(tokens[1])

    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        it = iter(tokens)
        next(it)
        next(it)
        nums = list(map(int, it))
        keys = [(nums[i + 2] << 32) | (nums[i] << 16) | nums[i + 1]
                for i in range(0, len(nums), 3)]
        keys.sort()

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for k in keys:
            u = (k >> 16) & 0xFFFF
            v = k & 0xFFFF
            if u == v:
                continue
            # find root of u, halving the path on the way up
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            # find root of v, halving the path on the way up
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                # union by size: attach the smaller tree under the larger
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += k >> 32
                taken += 1
                if taken == need:
                    break
        answer = total if taken == need else -1

    with open(out_path, "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
