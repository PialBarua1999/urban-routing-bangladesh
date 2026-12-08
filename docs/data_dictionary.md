# Data dictionary

All coordinates use a synthetic planar frame. Distances are in kilometres. Time is measured in minutes from the first dispatch. IDs are local to an instance. JSONL archives contain one complete JSON object per line and can be streamed with Python's gzip module. No file contains a real address or a GPS trace.

| File | Key / cardinality | Contents |
|---|---|---|
| results/instances.jsonl.gz | key, 230 records | Full world input per case, including all masked and true states |
| results/tours.jsonl.gz | key + method, 920 records | Complete ordered trips and vehicle movements |
| results/runs.csv | key + method, 920 rows | One policy outcome per case |
| results/summary.csv | split + variant + method | Means over that group, including n; stress rows need a matched reference for comparison |
| results/paired_effects.csv | baseline + metric | Rolling-minus-baseline mean and descriptive bootstrap interval across primary seed blocks |
| results/manifest.json | One per run batch | Python versions, solver version, platform, run count and configuration digest |
| results/dashboard.html | Primary seed 101 | Replay for 16 worlds and four policies per world; all other traces are in the archive |

## Instance fields

- **xy, depot.** The index in xy is the integer node ID. Depot indexes the same array.
- **roads.** Each record is [u, v, length_km, free_flow_minutes_per_km]. Edges are undirected. Position in this array is the edge ID.
- **states.** states[period][edge] is [pace multiplier, closed, observation missing]. Period is the integer floor of clock / 12. Truth is retained here for reproducibility. Planning masks missing states, while execution uses the true state.
- **orders.** Each record has its ID, destination node, release, earliest service, due, integer demand and service duration. Several orders may share a node. Due refers to service start.
- **capacities.** Vehicle ID indexes the vector. Vehicles start empty and available at the depot.

## Tour fields

Each trip contains vehicle, depart, finish, km, travel, load, capacity, stops and track. Stops are [order ID, actual service start, positive lateness]. Track samples are [node ID, event minute]. A repeated node records service completion after any early wait. Travel includes closure waiting. Every trip starts and ends at the depot. A closed edge is entered only after it reopens. Track data have node-event resolution and do not contain interpolation or sub-edge locations.

## Run metrics

| Field | Definition |
|---|---|
| km | Sum of edge lengths including empty returns |
| travel_min | Moving time plus time waiting for roads to reopen |
| duty_min | Sum of tour finish minus departure; includes travel, waiting and service |
| cost | 12 × km + duty_min + 8 × tours, arbitrary operating units |
| tardy_min | Total positive minutes after due at service start |
| unserved | Number of orders never dispatched |
| on_time_pct | 100 × orders served by due / orders released |
| load_pct | 100 × sum of dispatched loads / sum of capacities of dispatched vehicles over all trips; zero if no trips |
| objective | cost + km + travel_min + 5 × tardy_min + 500 × unserved |
| hard_feasible | Run-time check on capacity and unique delivery. The separate archive audit also checks releases, clocks, depot continuity and edge traversal. |
| all_on_time | One if every order is served by its deadline, otherwise zero |
| tours | Number of vehicle departures, including repeated trips by the same vehicle |
| runtime_s | Wall seconds for one simulation; machine and load dependent |

Read one archived case:

```python
import gzip
import json
with gzip.open("results/instances.jsonl.gz", "rt", encoding="utf8") as source:
    instance = json.loads(next(source))
print(instance["key"], instance["world"]["orders"][0])
```
