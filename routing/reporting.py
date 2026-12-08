"""Tabulate paired effects and assemble the standalone browser replay."""
import csv
import json
import random
from statistics import mean


def table(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def publish(out,rows,examples,root):
    metrics=list(rows[0])[7:]
    groups={}
    for r in rows:
        key=(r["split"],r["variant"],r["method"])
        groups.setdefault(key,[]).append(r)
    table(out/"summary.csv", [dict(split=s,variant=v,method=m,n=len(g),
          **{k:mean(row[k] for row in g) for k in metrics}) for (s,v,m),g in groups.items()])
    ref=[r for r in rows if r["split"]=="evaluation"]
    index={(r["key"],r["method"]):r for r in ref}
    effects=[]
    for baseline in ("distance","greedy","ortools"):
        for metric in ("objective","on_time_pct","cost","unserved"):
            byseed={}
            for row in ref:
                if row["method"]=="rolling":
                    delta=row[metric]-index[row["key"],baseline][metric]
                    byseed.setdefault(row["seed"],[]).append(delta)
            d=[mean(values) for values in byseed.values()]
            rng=random.Random(79)
            boot=sorted(mean(rng.choices(d,k=len(d))) for _ in range(4000))
            effects.append(dict(baseline=baseline,metric=metric,delta=mean(d),
                                low=boot[99],high=boot[3899],seed_blocks=len(d)))
    table(out/"paired_effects.csv",effects)
    template=(root/"routing/dashboard_template.html").read_text(encoding="utf8")
    (out/"dashboard.html").write_text(template.replace("/*DATA*/[]",json.dumps(examples,separators=(",",":"))),
                                      encoding="utf8")
