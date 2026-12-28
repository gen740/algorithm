"""Find a half-scaled H8 by adding and subtracting sums in a fixed partition.

A vertex is a signed sum of inputs divided by two, identified up to sign.
Moving along an edge adds/subtracts one sum that was already formed while
building the initial vertex. This is a finite Steiner tree on 128 vertices.
"""

from heapq import heappop, heappush
from itertools import combinations


def search(sign_mask, groups):
    def norm(x):
        return min(x, 255 ^ x)

    graph = []
    for state in range(128):
        graph.append({norm(state ^ s) for s in groups if state & s in (0, s)})
    goals = [
        norm(sign_mask ^ sum((1 << j) for j in range(8) if (k & j).bit_count() % 2))
        for k in range(8)
    ]
    limit = 1 << len(goals)
    dist = [[999] * 128 for _ in range(limit)]
    froms = [[None] * 128 for _ in range(limit)]
    for i, goal in enumerate(goals):
        dist[1 << i][goal] = 0
    for bits in range(1, limit):
        costs = dist[bits]
        done = froms[bits]
        other = (bits - 1) & bits
        while other > bits // 2:
            c1 = dist[other]
            c2 = dist[bits ^ other]
            for i in range(128):
                v = c1[i] + c2[i]
                if v < costs[i]:
                    costs[i] = v
                    done[i] = (other, bits ^ other)
            other = (other - 1) & bits
        queue = []
        for i, k in enumerate(costs):
            if k < 999:
                heappush(queue, (k, i))
        while queue:
            k, i = heappop(queue)
            if k != costs[i]:
                continue
            for j in graph[i]:
                if costs[j] > k + 1:
                    costs[j] = k + 1
                    done[j] = i
                    heappush(queue, (k + 1, j))

    def trace(bits, state):
        prev = froms[bits][state]
        if isinstance(prev, int):
            yield state, prev
            yield from trace(bits, prev)
        elif prev:
            for half in prev:
                yield from trace(half, state)

    return dist[-1][0], tuple(trace(limit - 1, 0)), goals


if __name__ == "__main__":
    g = tuple(1 << i for i in range(8)) + (3, 12, 48, 192, 15, 240)
    for a, b in combinations(range(8), 2):
        bits = (1 << a) | (1 << b)
        r = search(bits, g)
        print(bits, r[0])
        if r[0] <= 12:
            print(r)
            break
