# Architecture

One row per piece: what it takes in, what it gives out, and what a company would run instead. Grows as we build. The picture of how they connect is in the [README](../README.md#how-it-works).

| Piece | In → out | Code | Real-world version |
|---|---|---|---|
| Solver | wind, leaks → gas maps `(B, 64, 64)` | `solver.py` | A GPU simulation service or cluster jobs, often a finer 3D model |
| Scenario | seed → one hidden world | `scenarios.py` | A versioned scenario library, used as regression tests |
| Sensors | place → gas reading or nothing; mast wind | `sensors.py` | Drone and sensor drivers, or replayed logs, behind the same interface |
| Leak finder | wind, readings → leak spot, strength, 90% ranges | `finder.py` | A worker that keeps its maps in memory, fed by a stream of readings |
| Scoring | hidden world, answer → error, range check | `evaluate.py`, `sweep.py` | An evaluation job that runs on every change and blocks bad releases |
| Baseline service | wind + readings → estimate, warnings, saved record | `service.py` | An API behind a login, with a queue for slow jobs and a managed database |
| Records and links | question, answer, readings used → linked rows; later, the evidence behind an answer | `store.py`, rules in `ontology.py` | A shared database such as PostgreSQL, with tested upgrade scripts; a graph database only if questions follow long chains of links |

**Boundary that matters:** only the simulated sensors and the scorer see the hidden world. The finder is handed the sensors, nothing more.

## Leak finder: slow once, then fast

- **Building the maps is the slow part:** about 5 s on the Mac GPU, 32 s on the CPU. It needs only the wind.
- **Each reading is then a quick lookup and update,** with no solver run.
- So a real service would build the maps in a **background job** when the wind arrives, keep them in a **cache** labelled by wind, and answer each reading straight away.
- **How it fails:** the wind shifts and the cached maps are quietly wrong. It needs an expiry rule and a check that the readings still fit.
- **AETHER's gap:** the service keeps the maps for the last 8 winds, but only reuses them for exactly the same wind, and a new wind makes the caller wait about 5 s. Fine for one user ([notebook 03](../notebooks/03-baseline-service.ipynb)).
