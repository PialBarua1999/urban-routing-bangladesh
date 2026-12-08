# Reference release verification

The full experiment ran twice on Linux x86-64 with CPython 3.15.2 for simulation and CPython 3.12.16 for OR-Tools 9.14.6206. The first run and the locked-environment reproduction matched on every non-timing outcome in the 920-row metrics table. The archived reference is the locked-environment run.

The physical trace audit reconciled every tour with road lengths, closure waits, service windows, vehicle occupancy, payload and depot return. Four regression tests passed. A browser smoke test exercised all 64 scenario and policy selections (16 worlds times four methods), end-of-run counters and clock playback. The PDF was rendered and its nine pages inspected. Windows and macOS were not executed in this release.

For a fresh audit run `python verify_results.py results`. Re-run the experiment using `python launch.py`. Timing includes solver-worker communication and will vary by machine.
