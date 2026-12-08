"""Shared depot dispatch, policy decisions and edge-entry execution."""
from time import perf_counter
from .world import Roads


def plan(method, p, solver):
    orders, caps, times = p["orders"], p["caps"], p["times"]
    if method == "ortools":
        return solver(p)
    routes = [[] for _ in caps]
    loads = [0]*len(caps)
    pool = set(range(len(orders)))

    def score(route):
        if not route:
            return 0
        t, previous, cost = p["now"], 0, p["tour_cost"]
        for j in route:
            o = orders[j]
            t = max(t + times[previous][j+1], o["earliest"])
            cost += p["costs"][previous][j+1] + p["tardy_weight"]*max(0, t-o["due"])
            t += o["service"]
            previous = j+1
        return cost + p["costs"][previous][0]

    while pool:
        options = []
        for k, route in enumerate(routes):
            last = route[-1]+1 if route else 0
            base = score(route) if method == "rolling" else 0
            for j in sorted(pool):
                if loads[k]+orders[j]["demand"] > caps[k]:
                    continue
                if method == "rolling":
                    for pos in range(len(route)+1):
                        delta = score(route[:pos]+[j]+route[pos:])-base
                        if delta < p["unserved_weight"]:
                            options.append((delta, j, k, pos))
                else:
                    metric = p["kms"][last][j+1] if method == "distance" else times[last][j+1]
                    options.append((metric, j, k, len(route)))
        if not options:
            break
        _, j, k, pos = min(options)
        routes[k].insert(pos, j)
        loads[k] += orders[j]["demand"]
        pool.remove(j)
    return routes


def simulate(w, method, cfg, solver=None):
    roads = Roads(w)
    orders, depot, caps = w["orders"], w["depot"], w["capacities"]
    free = [0.0]*len(caps)
    assigned, tours = set(), []
    started = perf_counter()
    step = cfg["dispatch_interval"]*(2 if w["variant"] == "slow_dispatch" else 1)
    for now in range(0, cfg["last_dispatch"]+1, step):
        ready = [o for o in orders if o["release"] <= now and o["id"] not in assigned]
        fleet = [k for k, t in enumerate(free) if t <= now]
        if not ready or not fleet:
            continue
        nodes = [depot]+[o["node"] for o in ready]
        paths, km, minutes = {}, {}, {}
        for src in sorted(set(nodes)):
            parent = roads.paths(src, now, method == "distance")
            for dst in sorted(set(nodes)):
                path, v = [], dst
                while v != src:
                    u, e = parent[v]
                    path.append((e, v))
                    v = u
                pair = src, dst
                paths[pair] = list(reversed(path))
                km[pair] = sum(w["roads"][e][2] for e, _ in path)
                minutes[pair] = sum(roads.estimate(e, now) for e, _ in path)
        def matrix(d):
            return [[d[a,b] for b in nodes] for a in nodes]
        cost = {key: d*(cfg["distance_weight"]+cfg["unit_cost_km"]) +
                minutes[key]*(cfg["drive_weight"]+cfg["unit_cost_duty_min"]) for key,d in km.items()}
        payload = dict(cfg, orders=ready, caps=[caps[k] for k in fleet], now=now,
                       kms=matrix(km), times=matrix(minutes), costs=matrix(cost))
        for vehicle, route in zip(fleet, plan(method, payload, solver), strict=True):
            if not route:
                continue
            load = sum(ready[j]["demand"] for j in route)
            assert load <= caps[vehicle]
            t, u, distance, drive = float(now), depot, 0., 0.
            stops, track = [], [[u,t]]
            for j in route+[None]:
                o = ready[j] if j is not None else None
                dest = o["node"] if o else depot
                for edge, v in paths[u,dest]:
                    elapsed = roads.traverse(edge, t)
                    t += elapsed
                    drive += elapsed
                    distance += w["roads"][edge][2]
                    track.append([v,t])
                u = dest
                if o:
                    assert o["id"] not in assigned and o["release"] <= now
                    assigned.add(o["id"])
                    t = max(t,o["earliest"])
                    stops.append([o["id"],t,max(0,t-o["due"])])
                    t += o["service"]
                    track.append([u,t])
            free[vehicle] = t
            tours.append(dict(vehicle=vehicle,depart=now,finish=t,km=distance,travel=drive,
                              load=load,capacity=caps[vehicle],stops=stops,track=track))
    metrics = measure(tours, orders, cfg)
    metrics["runtime_s"] = perf_counter()-started
    return metrics,tours


def measure(tours, orders, c):
    stops = [s for r in tours for s in r["stops"]]
    n = len(orders)
    km = sum(r["km"] for r in tours)
    drive = sum(r["travel"] for r in tours)
    duty = sum(r["finish"]-r["depart"] for r in tours)
    cost = km*c["unit_cost_km"] + duty*c["unit_cost_duty_min"] + len(tours)*c["tour_cost"]
    delay = sum(s[2] for s in stops)
    unserved = n-len(stops)
    return dict(km=km,travel_min=drive,duty_min=duty,cost=cost,tardy_min=delay,
                unserved=unserved,on_time_pct=100*sum(s[2]==0 for s in stops)/n,
                load_pct=100*sum(r["load"] for r in tours)/max(1,sum(r["capacity"] for r in tours)),
                objective=cost+km*c["distance_weight"]+drive*c["drive_weight"]+
                          delay*c["tardy_weight"]+unserved*c["unserved_weight"],
                hard_feasible=int(all(r["load"]<=r["capacity"] for r in tours) and
                                  len({s[0] for s in stops})==len(stops)),
                all_on_time=int(len(stops)==n and all(s[2]==0 for s in stops)), tours=len(tours))
