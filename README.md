# Multi-Structure Urban Routing and Dynamic Load Optimization
## A synthetic simulation and real-world readiness framework for Bangladesh

This research repository asks how a depot should allocate parcels and choose routes when traffic changes, new orders arrive and only returned vehicles can take another load. Four dispatch policies face the same released orders and physical road conditions. The package includes a completed computational study, a paper with editable source, all generated data and an offline route replay.

**Scope.** Streets, demand, traffic observations, closures and costs are synthetic. Bangladesh provides the operational motivation. None of the coordinates represents a named street, and the cost unit is not BDT.

### Start here

| Reader goal | Entry point |
|---|---|
| Read the findings and mathematical model | [Research paper](paper/Urban_Routing_Research_Paper.pdf) |
| Replay a working example immediately | Open [the dashboard](results/dashboard.html) in a browser after extracting the ZIP. Select a network/profile and policy, then move or play the clock. On GitHub, download the file to use it. |
| Inspect inputs without writing code | [Readable example instance](data/example_grid_mixed.json) and [data dictionary](docs/data_dictionary.md) |
| Inspect all runs and uncertainty | [Run table](results/runs.csv), [means](results/summary.csv), [paired contrasts](results/paired_effects.csv) |
| Examine assumptions before extending the work | [Study configuration](configs/study.json), manuscript sections 3–5 and [paper and replication guide](docs/research_workflow.md) |

### Run in VS Code

1. Extract the repository to a writable folder and open that folder in VS Code. Install the Microsoft Python and Python Debugger extensions if using the Run and Debug button.
2. Choose **Python: Select Interpreter** and select Python 3.15.2. In the integrated terminal enter the command below, or choose **Reproduce the routing study** from Run and Debug.

```sh
python launch.py
```

On Windows, `py -3.15 launch.py` explicitly selects the 3.15 installation. On systems where Python is named `python3.15`, use `python3.15 launch.py`. First execution needs internet access, a working pip/venv installation and permission to create local environments. The launcher uses uv, installing it locally when absent, and provisions the locked Python 3.12 OR-Tools environment. It runs every case, writes a new dashboard and tables to `reproduction/`, then audits each physical trace. Open `reproduction/dashboard.html` to inspect the new output. Archived evidence in `results/` is preserved by the default command.

**Verified environment:** Linux x86-64, CPython 3.15.2 simulator, CPython 3.12.16 solver worker, OR-Tools 9.14.6206. The core has no third-party imports. The separate worker communicates over local standard input/output. This avoids requiring an OR-Tools wheel for the user's 3.15 interpreter. The Windows launch configuration is included. Execution was verified on Linux.

```sh
python launch.py --quick
python -m unittest discover -s tests -v
python verify_results.py results
```

Quick mode uses one seed in each split, keeping all structures, policies and stress factors. Its uncertainty outputs are for smoke testing. Both launcher modes use the same default reproduction folder. To keep a separate quick run, pass `--output quick_run` and audit it using `python verify_results.py quick_run`. Run verification with Python assertions enabled (the normal default).

For an existing solver installation, use `python run_study.py --solver-python "/path/to/solver/python" --output reproduction`. The alternative bypasses uv and requires the documented OR-Tools version for a like-for-like comparison. Cached packages or a preinstalled worker are sufficient for offline simulation. Reading the archived paper, plots, inputs and dashboard always works offline.

### Study design

| Split | Structures | Profiles | Seeds | Instances |
|---|---:|---:|---:|---:|
| Development | 3, excluding hybrid | Mixed | 11–12 | 6 |
| Main evaluation | 4 | All 4 | 101–108 | 128 |
| Stress | 4 | Mixed, with 6 perturbations | 101–104 | 96 |

The four policies produce 920 policy runs. A profile is crossed with geometry, so a commercial profile can occur on a radial, hybrid, grid or irregular graph. The stress comparison uses matched mixed-profile references. Grid, radial and hybrid have a fixed structural template for a given size and seed-dependent edge attributes. Irregular topology also changes with the seed.

Road states update every 12 minutes. Dispatch occurs every 6 minutes through minute 96. Packages can wait for another dispatch. Once a loaded vehicle leaves, its stops and road path are committed. Edge speeds, waiting for closed roads and actual vehicle return are evaluated at execution time. Earliest service is mandatory. Late service is allowed and penalized. No machine-learning training or external traffic service is required.

### Primary results

| Policy | Loss ↓ | On-time orders (%) ↑ | Load fill (%) ↑ | Cost units ↓ |
|---|---:|---:|---:|---:|
| Distance Dijkstra + nearest append | 2379.67 | 68.72 | 76.34 | 1120.17 |
| Traffic-aware greedy append | 2244.21 | 71.71 | 74.10 | 1176.08 |
| Repeated OR-Tools CVRPTW | 1988.10 | 74.06 | 74.50 | 1145.57 |
| Rolling load-aware insertion | 2291.90 | 67.81 | 77.06 | 1197.23 |

Means cover the 128 main-evaluation instances per policy. The simulator completed all 920 runs twice on the verified platform with equal non-timing metrics. The full trace audit passed. The highest observed load fill coincided with fewer timely deliveries than the solver baseline. These numbers are conditional on the specified weights, generators and small fleet.

![Comparison of synthetic dispatch policies](figures/policy_comparison.png)

### Repository map

| Path | Purpose |
|---|---|
| `routing/world.py` | Seeded geometry, demand, edge states, partial observations and Dijkstra paths |
| `routing/engine.py` | Shared dispatch, route insertion, greedy policies, physical execution and scoring |
| `routing/solver.py` | Isolated OR-Tools CVRPTW worker |
| `routing/reporting.py`, `routing/dashboard_template.html` | Aggregation, seed-block bootstrap and portable interactive replay |
| `run_study.py`, `launch.py` | Experiment orchestration and VS Code entry point |
| `solver_env/` | Solver dependency specification and cross-platform uv lock |
| `verify_results.py`, `tests/` | Trace reconciliation and targeted regression checks |
| `results/` | Full compressed inputs, tour traces, CSVs, provenance and dashboard |
| `figures/`, `analysis/` | Publication figures and their regeneration script |
| `paper/`, `docs/` | Manuscript, references, print stylesheet, data dictionary and extension instructions |

The repository is ready to import into a new GitHub repository. Commit the extracted project contents with the supplied ignore rules. The manuscript has no invented author, affiliation, funding statement or journal placement. Add verified authorship and choose a distribution licence when publishing under your name.
