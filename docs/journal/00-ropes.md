# The ropes

How real companies build the system around code like ours: platform, services, data, infra and AI engineering. One line each, newest last.
Drafted by Claude from our chat; rewrite in your own words.

| Day | Rope | The idea | Where it shows up in AETHER |
|---|---|---|---|
| 1 | Ports and adapters (touched, taught on day 2) | The core talks to one interface; simulator, recorded data or a drone plug in behind it | `Sensors` in `docs/PLAN.md` |
| 1 | Storage by access pattern (touched, taught on day 3) | Records in a database, big arrays as files, hidden truth in a separate store | SQLite decision in `docs/PROGRESS.md` |
| 1 | Simulation in the loop (touched, taught on day 2) | Test against a simulator first because real data is scarce; expect a sim-to-real gap | The pretend world in [04](04-leak-finder-setup.md) |
| 2 | Mutation testing | Break the code on purpose to check the tests notice; each test only catches what it was built for | Removed the clean-air padding: only the edge test failed ([05](05-diffusion-solver.md)) |
| 2 | Code review by severity | Sort findings must fix → should fix → note → nit; approve once the must-fixes are done, never hold a change over nits | Review of `wind_rate`, which led to the shared `_net_inflow` ([06](06-wind-solver.md)) |
| 3 | Slow once, then fast (written up, not yet talked through) | Do the expensive work ahead in a background job, cache it, and answer requests by lookup; the risk is a stale cache | The 576 maps depend only on the wind ([10](10-bayesian-leak-finder.md), [architecture](../ARCHITECTURE.md)) |
| 3 | A database in a file or on a server | SQLite is one file read by a library: right for one user. PostgreSQL runs as its own program: right when many people write at once | `data/aether.db`, `store.py` ([11](11-service-and-links.md)) |
