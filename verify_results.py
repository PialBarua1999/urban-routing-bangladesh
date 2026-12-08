"""Audit every stored tour against its instance and reconcile every reported outcome."""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path
from routing.engine import measure
from routing.world import Roads


def check(w, tours):
    road=Roads(w)
    edge={tuple(sorted(r[:2])):i for i,r in enumerate(w["roads"])}
    orders=w["orders"]
    used=set()
    ends=[0]*len(w["capacities"])
    for tour in tours:
        k=tour["vehicle"]
        assert tour["depart"]>=ends[k]
        ends[k]=tour["finish"]
        assert tour["capacity"]==w["capacities"][k]
        assert tour["load"]==sum(orders[i]["demand"] for i,_,_ in tour["stops"])<=tour["capacity"]
        track=iter(tour["track"])
        node,t=next(track)
        assert node==w["depot"] and t==tour["depart"]
        stops=iter(tour["stops"])
        km=travel=0
        for dest,arrive in track:
            if dest!=node:
                e=edge[tuple(sorted((dest,node)))]
                elapsed=road.traverse(e,t)
                travel+=elapsed
                km+=w["roads"][e][2]
                assert math.isclose(t+elapsed,arrive)
            else:
                i,start,late=next(stops)
                o=orders[i]
                assert i not in used and o["release"]<=tour["depart"] and o["node"]==dest
                assert math.isclose(max(t,o["earliest"]),start) and math.isclose(start+o["service"],arrive)
                assert math.isclose(late,max(0,start-o["due"]))
                used.add(i)
            node,t=dest,arrive
        assert next(stops,None) is None and node==w["depot"]
        assert math.isclose(t,tour["finish"]) and math.isclose(km,tour["km"]) and math.isclose(travel,tour["travel"])


def audit(folder):
    c=json.loads((Path(__file__).parent/"configs/study.json").read_text())
    with gzip.open(folder/"instances.jsonl.gz","rt") as worlds, gzip.open(folder/"tours.jsonl.gz","rt") as logs, (folder/"runs.csv").open() as f:
        rows=csv.DictReader(f)
        count=0
        for line in worlds:
            item=json.loads(line)
            for method in c["methods"]:
                log=json.loads(next(logs))
                row=next(rows)
                assert item["key"]==log["key"]==row["key"] and row["method"]==log["method"]==method
                check(item["world"],log["tours"])
                metrics=measure(log["tours"],item["world"]["orders"],c)
                assert all(math.isclose(float(row[k]),v,abs_tol=1e-8) for k,v in metrics.items())
                count+=1
        assert next(logs,None) is None and next(rows,None) is None
    assert count==json.loads((folder/"manifest.json").read_text())["runs"]
    print(f"Verified {count} policy runs, physical traces and metric rows.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path,nargs="?",default=Path(__file__).parent/"results")
    audit(p.parse_args().folder)
