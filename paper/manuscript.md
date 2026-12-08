---
title: "Multi-Structure Urban Routing and Dynamic Load Optimization"
subtitle: "A synthetic simulation and real-world readiness framework for Bangladesh"
lang: en
---

## Abstract

A depot dispatcher must choose which parcels to load before knowing later demand or the road conditions a driver will encounter. We compared four dispatch policies on identical streams of released orders, observed road conditions and vehicle returns. The primary design crossed four network structures with four operating profiles and eight seeds, giving 128 paired instances. Six development instances and 96 stress instances brought the total to 230. The proposed rolling insertion engine filled 77.06% of dispatched capacity and delivered 67.81% of all orders on time. A repeated OR-Tools capacitated time-window solver achieved 74.50% load utilization and 74.06% on-time delivery. The rolling engine incurred 303.80 more composite loss points per instance on average than OR-Tools. Network structure, closures and resource pressure changed service outcomes. All physical traces passed checks for vehicle capacity, release times, service and return chronology. These findings establish a reproducible synthetic benchmark. Applying its rankings to a Bangladeshi city requires further evidence on streets, traffic, order arrivals and fleet operations.

**Keywords** — dynamic vehicle routing, time windows, load allocation, computational simulation, Bangladesh, external validation.

## 1. Problem and research questions

Dhaka's congestion and Bangladesh's urban transport infrastructure constraints motivate the setting [@wb2021]. A least-distance path between two customers solves only one part of a delivery operation. Sending a nearly full vehicle towards several distant stops can leave little fleet capacity at the depot when urgent orders arrive. The operational problem is to select loads, vehicles and visit sequences under partial information while accounting for delayed and unserved deliveries.

The objectives are to isolate differences among dispatch policies, test the stability of those differences across structures and perturbations, and specify the evidence required for field validation. Three questions guide the analysis.

1. With identical order releases and road states, how do four policies trade distance, cost, punctuality and dispatched capacity?
2. How do policy outcomes change on a withheld network family, under restricted capacity and under degraded observations or operating conditions?
3. Which inputs and independent checks are needed to translate a synthetic comparison into evidence about a real depot?

## 2. Related work and contribution

| Research stream | Established result or design | Consequence for this experiment |
|---|---|---|
| Capacitated routing | Diverse CVRP benchmark instances expose differences among methods [@uchoa2017]. | Vary geometry and vehicle capacity, and report the comparison on common instances. |
| Time windows | Window placement and tightness affect routing heuristics, including insertion [@solomon1987]. | Keep earliest service hard and measure lateness against a soft deadline. |
| Dynamic information | Dynamic VRP distinguishes decisions using available information from later updates [@pillac2013]. Dispatch waves allow repeated depot decisions [@klapp2018]. | Release orders progressively and fix the manifest of each departed vehicle. |
| Dynamic benchmarking | The EURO Meets NeurIPS competition includes static and dynamic VRPTW settings [@kool2022]. | Include a solver that can also replan at every dispatch opportunity. |
| Time-varying travel | Edge travel times can depend on the time of travel [@ichoua2003]. | Separate dispatch estimates from actual edge-entry conditions and record closure waiting. |
| Model validity | Verification and intended-use validation require different evidence [@sargent2013]. OSMnx can acquire street geometry [@boeing2017]. | Audit synthetic traces now and define checks for a future geometry and field-data study. |

The gap addressed here is an **evaluation gap within this study's scope**. A dispatcher needs to know whether a load-efficient policy remains timely across different networks, how observation loss changes the ranking, and which conclusions survive a change of data source. The cited work supplies the individual concepts. The contribution is their joint operationalization in an inspectable Bangladesh-inspired experiment. This targeted review does not establish priority for a new algorithm.

## 3. Conceptual framework and scenario construction

**Causal sequence.** Geometry determines the available paths. The operating profile and seed determine orders and exogenous edge states. At each dispatch wave, the policy sees released orders, observed road conditions and vehicles currently at the depot. Its load and route decisions determine which paths are entered and when. Realized travel and service times then determine subsequent vehicle availability. Paired evaluation holds exogenous inputs fixed across methods while allowing their fleet states to diverge.

![Four synthetic road families for seed 101. The square indicates the depot. Lines show two-way roads.](../figures/road_structures.png)

Each reference instance has 25 nodes, 24 parcel orders and three vehicles with capacities 8, 9 and 10 abstract load units. The grid has orthogonal links. The radial graph has rings, radial spokes and selected central connections. The irregular graph connects random points to a preceding neighbour and adds local nearest-neighbour links. The hybrid adds diagonal connectors to a grid. Edge length equals geometric distance multiplied by a uniform factor from 0.8 to 1.15, floored at 0.05 km. Free-flow pace takes one of three values, 2.2, 3.0 or 3.8 minutes/km.

| Operating profile | Synthetic mechanism | Bangladesh-inspired interpretation |
|---|---|---|
| Dense | The peak travel-time multiplier rises to 1.75. | A congestion-prone urban core. |
| Commercial | Each order has a 65% chance of selecting one of three demand hubs. | Repeated deliveries to market or warehouse clusters. |
| Mixed | Dispersed orders on roads with heterogeneous base paces. | Movement across faster links and slower local streets. |
| Disruption | Closure probability per edge-period increases from 0.012 to 0.09. | Intermittent access loss, for example during waterlogging. |

The other profiles use a 1.35 peak multiplier. All profiles also receive independent multiplicative jitter from 0.9 to 1.3. The peak covers minutes 24 through 71.99. Traffic updates every 12 minutes. Unobserved edges revert to free-flow pace in planning, including when their true state is closed. A known closure receives a waiting proxy until the next update. During execution a vehicle waits until the edge actually reopens. Open-edge pace is sampled at entry and held through that traversal. Consecutive closed periods extend the wait. After the 24 generated periods, free-flow travel resumes. These assumptions permit discontinuities in travel time and do not enforce a continuous FIFO traffic model.

An order is initially available with probability 0.4. Otherwise its release minute is sampled uniformly from 1 to 85. Its earliest service is zero to eight minutes after release, with an additional 15 to 38 minutes until due. Integer demand is one to four units and service requires one to three minutes. A vehicle loads only at the common depot. Dispatched parcels stay aboard until delivered. The final dispatch is at minute 96 and committed trips may finish later.

## 4. Optimization model and implementation

Let a tour column r specify a departure wave, a vehicle k, a sequence of distinct orders, connecting road paths and a return to the depot. Let y(r) be a binary choice and u(i) indicate a final unserved order. Define distance D in km, edge travel and closure waiting T in minutes, total vehicle duty H in minutes, number of departures N and total positive service-start lateness L in minutes. The cost proxy is C = 12D + H + 8N. It is expressed in synthetic units. The realized evaluation loss is

**minimize J = C + D + T + 5L + 500 Σᵢ u(i).**

For every order i, the sum of chosen tours containing i, plus u(i), equals one. For each tour assigned to k, total parcel demand cannot exceed its capacity. Every included order must be released by departure. A service start equals the later of arrival and earliest service. The next traversal starts after service. L sums the positive differences between service start and deadline. At most one chosen tour for a vehicle may occupy any instant, with availability restored at depot return. Decisions at a wave depend only on information observed by that wave. Together these conditions define a multi-trip, non-anticipative route-selection problem with soft latest times. Hard physical feasibility and compliance with all deadlines are reported separately.

The scalar weights intentionally count movement both through the cost proxy and as a routing preference. No empirical willingness-to-pay interpretation is attached. The evaluation objective also counts waiting at a customer and service in H. For planning, both workload-aware methods approximate C using predicted edge times and a departure charge. Service and early waits advance the predicted clock but do not incur a separate duty charge in the planning surrogate. The OR-Tools soft bound measures lateness relative to the wave, clipping a past due time to zero. Consequently, overdue orders can have a different marginal priority from the rolling engine. No policy computes the global optimum of J.

| Policy | Assignment and routing rule at each six-minute wave |
|---|---|
| Distance | Append the feasible order–vehicle pair with minimum additional leg distance. Use distance-weighted Dijkstra paths. |
| Greedy | Append the feasible pair with minimum estimated leg time. Compute paths with observed travel-time weights. |
| OR-Tools | Solve a snapshot capacitated VRPTW with time and load dimensions, optional orders and soft deadlines. Use parallel cheapest insertion, greedy descent, integer hundredths and a 12-solution limit [@googlevrp]. |
| Rolling engine | Test each unassigned order at every insertion position of every available vehicle. Accept the smallest marginal increase in predicted weighted travel, tour and lateness cost below the unserved penalty. Repeat until no insertion qualifies. |

All policies receive the same opportunities to replan. Available vehicles can depart together. Orders omitted from a snapshot remain eligible at later waves. Dijkstra paths and the order sequence are committed at departure. Busy vehicles execute those paths even when later observations would favour a detour. This design isolates depot decisions and avoids giving one policy knowledge of future closures. The computational cost of rolling insertion grows with backlog, candidate positions and the length of the sequences rescored.

## 5. Experimental design and measurement

The primary evaluation comprises 4 structures × 4 profiles × 8 seeds (101–108). Two separate development seeds (11–12) use the first three families and the mixed profile. Hybrid is withheld from the development split. Policies are hand-specified and use no fitted parameters. The hybrid experiment tests algorithm transfer across a generator family. The remaining 96 instances use four structures, four evaluation seeds and six stress variants under the mixed profile. Each variant changes one named factor except the deliberately combined scale test. Development and stress runs are excluded from primary means.

Each policy sees the same realized instance, including masked observations. The observational unit for comparisons is the instance. To summarize uncertainty, first compute each rolling-minus-baseline difference on its paired instance. Average across the 16 cells within each seed, then resample the eight seed means with replacement 4,000 times. Report empirical 2.5% and 97.5% limits, conditional on these fixed geometry families and profiles. The eight seed blocks limit precision. These are descriptive intervals without multiple-comparison correction. An exploratory expectation was that improved loading could preserve punctuality. The comparison tests that expectation directly.

On-time delivery is the percentage of **all released orders** served at or before their due time. Unserved orders stay in its denominator. Utilization is total dispatched demand divided by the sum of vehicle capacity across dispatched tours. It measures load fill at departure. Fleet idle time is a separate concept. Runtime covers planning, simulation and metric calculation per instance, including the solver worker round trip, excluding interpreter startup, data generation and disk writes. Tests include overweight demand, masked closures, connected networks and invariance of initial departures to removal of unreleased orders. The independent trace traversal checks chronological service, physical edges, returned vehicles and load conservation.

## 6. Results

| Mean per primary instance | Distance | Greedy | OR-Tools | Rolling |
|---|---:|---:|---:|---:|
| Composite loss | 2379.67 | 2244.21 | 1988.10 | 2291.90 |
| Distance (km) | 62.21 | 67.01 | 65.05 | 68.72 |
| Travel incl. closure waits (min) | 255.70 | 250.77 | 245.32 | 257.22 |
| Operating cost (synthetic units) | 1120.17 | 1176.08 | 1145.57 | 1197.23 |
| Sum of tardiness (min) | 135.19 | 122.73 | 86.90 | 111.56 |
| Unserved orders | 0.53 | 0.27 | 0.20 | 0.42 |
| On-time delivery (%) | 68.72 | 71.71 | 74.06 | 67.81 |
| Dispatched load utilization (%) | 76.34 | 74.10 | 74.50 | 77.06 |
| Computation (ms) | 1.64 | 2.36 | 26.04 | 2.81 |

![Policy means across the 128 paired primary instances. Lower loss and higher punctuality are preferred.](../figures/policy_comparison.png)

OR-Tools had the lowest mean loss. Rolling used fewer tours than OR-Tools (8.45 versus 8.85 per instance) and filled more capacity, yet accumulated more travel and tardiness. A plausible mechanism is that the insertion rule rewards filling an existing trip while some orders benefit from another vehicle departing in parallel. The experiment records the association. An ablation of the departure charge would be needed to attribute causality to that term.

The rolling-minus-OR-Tools difference in loss was +303.80 points (seed-block interval +231.44 to +396.44). The corresponding punctuality difference was −6.25 percentage points (−7.91 to −4.72). Against distance dispatch, rolling's loss difference was −87.77 (−181.71 to +12.36). Against greedy dispatch it was +47.69 (−48.05 to +138.67). Neither latter interval establishes a stable direction for loss. Physical constraints passed in all 920 runs. An order's soft deadline could still be missed.

| Network | Distance on time (%) | Greedy | OR-Tools | Rolling |
|---|---:|---:|---:|---:|
| Grid | 65.0 | 70.1 | 70.6 | 67.1 |
| Radial | 81.2 | 81.8 | 85.0 | 75.3 |
| Irregular | 61.2 | 62.6 | 67.6 | 60.8 |
| Hybrid, withheld | 67.4 | 72.4 | 73.0 | 68.1 |

The radial cases yielded the highest punctuality for every method. The central depot and short hub connections are relevant competing explanations. Topology labels also change edge lengths, so these figures cannot isolate an effect of topology alone. On the withheld hybrid family the OR-Tools advantage over rolling persisted.

### Stress and sensitivity

| Mixed-profile condition | Rolling loss | OR-Tools loss | Rolling on time (%) | Rolling unserved |
|---|---:|---:|---:|---:|
| Matched reference | 2058 | 1807 | 73.96 | 0.06 |
| 35% missing traffic observations | 2113 | 1831 | 71.88 | 0.25 |
| 18% closure probability | 3542 | 2906 | 49.48 | 1.81 |
| Halved deadline slack | 2621 | 2533 | 42.45 | 0.06 |
| Vehicle capacities 5, 6 and 7 | 2836 | 2609 | 66.15 | 1.25 |
| Twelve-minute dispatch waves | 2133 | 1885 | 71.35 | 0.06 |
| 49 nodes and 48 orders | 12005 | 11055 | 34.90 | 18.50 |

Each row averages the same four seeds and four structures. The reference uses that matched subset rather than the entire primary sample. Missing observations had a smaller effect on rolling punctuality than physical closures. Short windows substantially reduced punctuality with little change in the unserved count. In the larger setting, both geography and demand grew while fleet capacity stayed fixed. Rolling runtime increased from 2.94 to 15.40 ms and 18.50 orders remained unserved. This is a two-size capacity-pressure test, insufficient to infer asymptotic complexity or maximum deployment scale.

## 7. Bangladesh-specific readiness assessment

A readiness assessment should connect each modelling assumption to a measurable field check [@sargent2013]. The present evidence supports internal simulation verification. The following validation design identifies the measurements required to evaluate external validity.

| Domain | Required evidence | Calibration and independent check |
|---|---|---|
| Street access | Dated, directed OSM geometry, surveyed one-way and turn restrictions, vehicle-specific access. | Map-match sampled traces, audit unreachable stops and compare observed path lengths by road class. |
| Congestion | Timestamped GPS or probe speeds by corridor, direction, day and peak period. | Fit time-bin travel distributions on early weeks. Evaluate held-out median absolute error and upper-quantile coverage. |
| Waterlogging and closures | Geocoded event start, end, blocked vehicle classes and reopening reports. | Fit spatially correlated closure durations. Check held-out event delay and detour distributions. |
| Orders and dwell | Pseudonymous releases, promised windows, service timestamps, parcel weights and depot coordinates. | Estimate release intensity, clustering and dwell distributions. Check held-out hourly counts and tardiness. |
| Fleet and cost | Payload limits, actual loading, driver shifts, fuel, maintenance and labour records. | Estimate trip and time cost by vehicle class. Compare total route-day cost with depot records. |
| Missingness | GPS gaps, transmission delays and coverage by road class. | Estimate conditional observation loss. Replay recorded gaps and compare route feasibility and ranking. |

Start with a dated geometry extract using OSMnx [@boeing2017]. Label that experiment **real road geometry with synthetic traffic and demand**. Next, separate calibration weeks from later test weeks and reserve another depot or service area for geographic transfer. Estimate parameters on calibration data, freeze the model, replay timestamped orders in information order and compare predicted route-day outcomes with dispatcher logs. A shadow pilot can run the proposed policy alongside normal operations before any intervention. Observed delivery times exist only for routes actually driven. Counterfactual routes require cautiously validated travel-time estimates or an appropriately designed prospective comparison.

Before inspecting test data, agree with the operator on tolerances for journey-time error, tail delay, service reliability and permissible route violations. Report results by peak period, neighbourhood and vehicle class, together with uncertainty across route-days. The package contains no local field records and no empirical pass/fail result for those criteria.

## 8. Limitations, future research and conclusion

The undirected graphs omit turns, one-way streets, heterogeneous vehicle access and loading queues. Synthetic traffic shocks are mostly independent across edges. Commercial clustering and depot centrality simplify actual demand. The planning horizon ends at a dispatch cutoff and permits returns after it. Arbitrary weights, small numbers of seeds and limited solver search affect the ranking. The one-step insertion engine lacks anticipation of future orders and cannot divert vehicles already carrying parcels. Predicted and realized time are computed from a common simulation model. A successful software replay therefore cannot establish calibration accuracy.

Priority extensions include factorial variation of road size and demand independently, objective-weight ablations, equal-time solver budgets and spatially persistent disruption processes. A validated second-depot study could test whether higher load utilization remains associated with lower punctuality under observed traffic. For the defined experiment, OR-Tools offered the best overall service–cost compromise under the stated objective. The rolling engine demonstrated a measurable utilization advantage whose service cost can be examined at the level of individual tours.

**Data and code availability.** The accompanying repository contains all seeded worlds, policy-level results, full traces, a locked solver environment and an offline timeline dashboard. The reference results can be reconstructed using the documented launcher. No personal data were collected.

# References
