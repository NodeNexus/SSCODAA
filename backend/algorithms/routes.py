"""Two graph problems on the warehouses an order comes from."""

import math

EARTH_RADIUS_KM = 6371


def distance_km(a, b):
    """Straight-line (great-circle) distance between two places with "lat" and "lon"."""
    lat1, lon1, lat2, lon2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def distance_table(places):
    return [[round(distance_km(a, b)) for b in places] for a in places]


def shortest_round_trip(table):
    """Travelling salesman with Held-Karp dynamic programming, O(2ⁿ × n²). Starts and ends at place 0.

    best[(visited, last)] is the shortest path that starts at 0, passes through every place in the bitmask
    `visited`, and stops at `last`.
    """
    n = len(table)
    if n == 1:
        return {"order": [0, 0], "distance": 0, "states": 1}
    best = {(1, 0): (0, None)}
    for visited in range(1, 1 << n):
        if not visited & 1:
            continue
        for last in range(n):
            if (visited, last) not in best:
                continue
            for nxt in range(1, n):
                if visited & (1 << nxt):
                    continue
                state = (visited | (1 << nxt), nxt)
                length = best[(visited, last)][0] + table[last][nxt]
                if length < best.get(state, (float("inf"),))[0]:
                    best[state] = (length, last)
    everything = (1 << n) - 1
    last = min(range(1, n), key=lambda place: best[(everything, place)][0] + table[place][0])
    distance = best[(everything, last)][0] + table[last][0]

    order, visited = [0], everything
    while last is not None:
        order.append(last)
        visited, last = visited ^ (1 << last), best[(visited, last)][1]
    return {"order": order[::-1], "distance": distance, "states": len(best)}


def cheapest_network(table):
    """Minimum spanning tree with Kruskal's algorithm and union-find, O(E log E)."""
    n = len(table)
    parent = list(range(n))

    def root(place):
        while parent[place] != place:
            parent[place] = parent[parent[place]]  # path halving keeps the trees flat
            place = parent[place]
        return place

    steps, total = [], 0
    for length, a, b in sorted((table[a][b], a, b) for a in range(n) for b in range(a + 1, n)):
        joins = root(a) != root(b)
        if joins:
            parent[root(a)] = root(b)
            total += length
        steps.append({"from": a, "to": b, "length": length, "used": joins})
        if sum(step["used"] for step in steps) == n - 1:
            break
    return {"steps": steps, "distance": total}
