"""Seeded geometry, order releases and exogenous edge states. Units: km, minutes."""
import heapq
import math
import random


def make_world(kind, profile, seed, variant):
    rng = random.Random(seed)
    side = 7 if variant == "large" else 5
    n = side * side
    xy = [(i % side, i // side) for i in range(n)]
    edges = set()

    def link(i, j):
        edges.add(tuple(sorted((i, j))))

    if kind == "radial":
        rings, spokes = (side - 1) // 2, (n - 1) // ((side - 1) // 2)
        xy = [(0, 0)]
        for ring in range(rings):
            for k in range(spokes):
                theta = 2 * math.pi * k / spokes
                xy.append(((ring + 1)*math.cos(theta), (ring + 1)*math.sin(theta)))
                i = 1 + ring * spokes + k
                link(i, 1 + ring * spokes + (k + 1) % spokes)
                if ring or k % 2 == 0:
                    link(i, i - spokes if ring else 0)
    elif kind == "irregular":
        xy = [(rng.random()*side, rng.random()*side) for _ in range(n)]
        for i in range(1, n):
            link(i, min(range(i), key=lambda j: math.dist(xy[i], xy[j])))
        for i in range(n):
            for j in sorted(set(range(n)) - {i}, key=lambda j: math.dist(xy[i], xy[j]))[:3]:
                link(i, j)
    else:
        for i in range(n):
            if i % side:
                link(i, i-1)
            if i >= side:
                link(i, i-side)
            if kind == "hybrid" and i >= side and i % side and i % 2:
                link(i, i-side-1)
    depot = 0 if kind == "radial" else min(range(n), key=lambda i: math.dist(
        xy[i], tuple(sum(p[k] for p in xy)/n for k in (0, 1))))
    roads = []
    for u, v in sorted(edges):
        km = max(.05, math.dist(xy[u], xy[v]) * rng.uniform(.8, 1.15))
        roads.append([u, v, round(km, 4), rng.choice([2.2, 3.0, 3.8])])
    nodes = [i for i in range(n) if i != depot]
    hubs = rng.sample(nodes, 3)
    orders = []
    for i in range(48 if variant == "large" else 24):
        release = 0 if rng.random() < .4 else rng.randint(1, 85)
        earliest = release + rng.randint(0, 8)
        slack = rng.randint(15, 38)
        destination = rng.choice(hubs if profile == "commercial" and rng.random() < .65 else nodes)
        orders.append(dict(id=i, node=destination, release=release, earliest=earliest,
                           due=earliest + (slack//2 if variant == "tight" else slack),
                           demand=rng.randint(1, 4), service=rng.randint(1, 3)))
    # Independent draws preserve paired exogenous shocks across stress variants.
    noise = random.Random(seed + 91273)
    states = []
    for period in range(24):
        row = []
        for _ in roads:
            jitter, closure, missing = [noise.random() for _ in range(3)]
            peak = (1.75 if profile == "dense" else 1.35) if 2 <= period <= 5 else 1
            probability = .18 if variant == "storm" else (.09 if profile == "disruption" else .012)
            row.append([round(peak*(.9+.4*jitter), 3), closure < probability,
                        missing < (.35 if variant == "missing" else .03)])
        states.append(row)
    return dict(kind=kind, profile=profile, seed=seed, variant=variant, xy=xy, roads=roads,
                depot=depot, orders=orders, capacities=[5, 6, 7] if variant == "low_capacity" else [8, 9, 10],
                states=states)


class Roads:
    def __init__(self, world):
        self.w = world
        self.adj = [[] for _ in world["xy"]]
        for e, (u, v, _, _) in enumerate(world["roads"]):
            self.adj[u].append((v, e))
            self.adj[v].append((u, e))

    def state(self, edge, time):
        period = int(time // 12)
        if period >= len(self.w["states"]):
            return (1, False, False)
        return self.w["states"][period][edge]

    def estimate(self, edge, time):
        _, _, km, pace = self.w["roads"][edge]
        factor, closed, missing = self.state(edge, time)
        if missing:
            return km * pace
        return km * pace * factor + (12 - time % 12 if closed else 0)

    def paths(self, source, time, by_distance):
        best = {source: 0}
        queue = [(0, source)]
        parent = {}
        while queue:
            cost, u = heapq.heappop(queue)
            if cost != best[u]:
                continue
            for v, edge in self.adj[u]:
                weight = self.w["roads"][edge][2] if by_distance else self.estimate(edge, time)
                if cost + weight < best.get(v, math.inf):
                    best[v] = cost + weight
                    parent[v] = (u, edge)
                    heapq.heappush(queue, (best[v], v))
        return parent

    def traverse(self, edge, time):
        start = time
        factor, closed, _ = self.state(edge, time)
        while closed:
            time = (int(time // 12) + 1)*12
            factor, closed, _ = self.state(edge, time)
        _, _, km, pace = self.w["roads"][edge]
        return time - start + km * pace * factor
