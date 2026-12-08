"""Render publication figures from the saved experiment. Run from any directory."""
import gzip
import json
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/"results"
out=root/"figures"
out.mkdir(exist_ok=True)
df=pd.read_csv(folder/"runs.csv")
ref=df.query("split == 'evaluation'")
methods=["distance","greedy","ortools","rolling"]
palette=["#677d91","#d89235","#19736a","#744c84"]
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False})
fig,axes=plt.subplots(1,2,figsize=(9,3.4),layout="constrained")
for ax,metric,title in zip(axes,["objective","on_time_pct"],["Composite loss (points)","On-time orders (% of all orders)"]):
    grouped=ref.groupby("method")[metric].mean().reindex(methods)
    bars=ax.bar(methods,grouped,color=palette)
    ax.bar_label(bars,fmt="%.1f",padding=3,fontsize=9)
    ax.set_ylim(0,grouped.max()*1.18)
    ax.set_title(title)
fig.savefig(out/"policy_comparison.png",dpi=180)
plt.close(fig)
worlds={}
with gzip.open(folder/"instances.jsonl.gz","rt") as f:
    for line in f:
        record=json.loads(line)
        w=record["world"]
        if record["key"].startswith("evaluation") and w["profile"]=="mixed" and w["seed"]==101:
            worlds[w["kind"]]=w
fig,axes=plt.subplots(1,4,figsize=(10,2.8),layout="constrained")
for ax,(kind,w) in zip(axes,worlds.items()):
    for u,v,*_ in w["roads"]:
        ax.plot(*zip(w["xy"][u],w["xy"][v]),color="#9ab0a8",lw=1)
    ax.scatter(*zip(*w["xy"]),s=12,color="#185f56")
    ax.scatter(*w["xy"][w["depot"]],s=45,marker="s",color="#bf5426")
    ax.set_title(kind.title())
    ax.axis("off")
    ax.set_aspect("equal")
fig.savefig(out/"road_structures.png",dpi=180)
plt.close(fig)
