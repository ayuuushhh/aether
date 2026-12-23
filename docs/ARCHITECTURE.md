# Architecture

One row per piece: what it takes in, what it gives out, and what a company would run instead. Grows as we build. The picture of how they connect is in the [README](../README.md#how-it-works).

| Piece | In → out | Code | Real-world version |
|---|---|---|---|
| Solver | wind, leaks → gas maps `(B, 64, 64)` | `solver.py` | A GPU simulation service or cluster jobs, often a finer 3D model |
| Scenario | seed → one hidden world | `scenarios.py` | A versioned scenario library, used as regression tests |
| Sensors | place → gas reading or nothing; mast wind | `sensors.py` | Drone and sensor drivers, or replayed logs, behind the same interface |
| Leak finder | wind, readings → leak spot, strength, 90% ranges | `finder.py` | A worker that keeps its maps in memory, fed by a stream of readings |
| Scoring | hidden world, answer → error, range check | `evaluate.py`, `sweep.py` | An evaluation job that runs on every change and blocks bad releases |

**Boundary that matters:** only the simulated sensors and the scorer see the hidden world. The finder is handed the sensors, nothing more.

## Leak finder: slow once, then fast

- **Building the maps is the slow part:** about 5 s on the Mac GPU, 32 s on the CPU. It needs only the wind.
- **Each reading is then a quick lookup and update,** with no solver run.
- So a real service would build the maps in a **background job** when the wind arrives, keep them in a **cache** labelled by wind, and answer each reading straight away.
- **How it fails:** the wind shifts and the cached maps are quietly wrong. It needs an expiry rule and a check that the readings still fit.
- **AETHER's gap:** we rebuild the maps for every run and keep nothing. Fine for one user; day 3's service is where this choice comes up.
