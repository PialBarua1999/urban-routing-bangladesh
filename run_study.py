"""Run paired simulation experiments and rebuild the offline dashboard."""
import argparse
import csv
import gzip
import hashlib
import json
import platform
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path
from routing.engine import simulate
from routing.world import make_world
from routing.reporting import publish

ROOT = Path(__file__).resolve().parent


def cases(c, quick):
    for group, seeds, kinds, profiles, variants in [
        ("development",c["development_seeds"],c["topologies"][:3],["mixed"],["reference"]),
        ("evaluation",c["seeds"],c["topologies"],c["profiles"],["reference"]),
        ("stress",c["stress_seeds"],c["topologies"],["mixed"],c["variants"][1:])]:
        for seed in seeds[:1] if quick else seeds:
            for kind in kinds:
                for profile in profiles:
                    for variant in variants:
                        yield group,seed,kind,profile,variant


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver-python", help="Python interpreter with the pinned OR-Tools package")
    parser.add_argument("--quick", action="store_true", help="one seed per split")
    parser.add_argument("--output", type=Path, default=ROOT/"reproduction")
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(exist_ok=True,parents=True)
    cfg = json.loads((ROOT/"configs/study.json").read_text())
    exe = args.solver_python or sys.executable
    check = subprocess.run([exe,"-c","import ortools, platform; from ortools.constraint_solver import pywrapcp, routing_enums_pb2; print(platform.python_version(), ortools.__version__)"],capture_output=True,text=True)
    if check.returncode:
        parser.error("Select the solver interpreter with --solver-python. See README.md. "+check.stderr)
    rows, examples = [], []
    with ExitStack() as stack:
        worker = stack.enter_context(subprocess.Popen([exe,"-u",str(ROOT/"routing/solver.py")],
                                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True))
        stack.callback(worker.stdin.close)
        def solve(p):
            worker.stdin.write(json.dumps(p)+"\n")
            worker.stdin.flush()
            return json.loads(worker.stdout.readline())
        worlds = stack.enter_context(gzip.open(out/"instances.jsonl.gz","wt",encoding="utf8"))
        logs = stack.enter_context(gzip.open(out/"tours.jsonl.gz","wt",encoding="utf8"))
        for split,seed,kind,profile,variant in cases(cfg,args.quick):
            world = make_world(kind,profile,seed,variant)
            key = f"{split}-{kind}-{profile}-{variant}-{seed}"
            worlds.write(json.dumps(dict(key=key,world=world),separators=(",",":"))+"\n")
            example = dict(key=key,xy=world["xy"],roads=[r[:2] for r in world["roads"]],
                           depot=world["depot"],orders=world["orders"],methods={})
            for method in cfg["methods"]:
                metrics,tours = simulate(world,method,cfg,solve)
                rows.append(dict(key=key,split=split,seed=seed,kind=kind,profile=profile,
                                 variant=variant,method=method,**metrics))
                logs.write(json.dumps(dict(key=key,method=method,tours=tours),separators=(",",":"))+"\n")
                if split=="evaluation" and seed==cfg["seeds"][0]:
                    example["methods"][method]=dict(metrics=metrics,tours=tours)
            if example["methods"]:
                examples.append(example)
    with (out/"runs.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    publish(out,rows,examples,ROOT)
    meta=dict(python=platform.python_version(),platform=platform.platform(),solver=check.stdout.strip(),
              config_sha256=hashlib.sha256((ROOT/"configs/study.json").read_bytes()).hexdigest(),
              cases=len(rows)//len(cfg["methods"]),runs=len(rows),quick=args.quick)
    (out/"manifest.json").write_text(json.dumps(meta,indent=2))
    print(json.dumps(meta,indent=2))


if __name__=="__main__":
    main()
