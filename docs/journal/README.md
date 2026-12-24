# Learning journal

One plain-English page per concept: diagrams, worked numbers, the tests, and what went wrong.

| | Page | Covers |
|---|---|---|
| 00 | [The ropes](00-ropes.md) | How production systems are built around code like this |
| 01 | [The gas equation](01-advection-diffusion.md) | Each term in plain words |
| 02 | [Forward Euler and stability](02-forward-euler-and-stability.md) | When a time step is too big |
| 03 | [Solver design](03-solver-design.md) | Five design choices and why |
| 04 | [Source finder setup](04-leak-finder-setup.md) | Forward vs inverse problems |
| 05 | [Solver: mixing](05-diffusion-solver.md) | Flux, borders and edges |
| 06 | [Solver: wind](06-wind-solver.md) | Upwind, smearing, the limited correction |
| 07 | [Solver: time stepping](07-time-stepping.md) | Stability and dimensional splitting |
| 08 | [The leak](08-leak-source.md) | Adding a source, shared between cells |
| 09 | [Scenarios and sensors](09-scenarios-and-sensors.md) | The pretend world and what a method may see |
| 10 | [Bayesian leak finder](10-bayesian-leak-finder.md) | Matching readings to 576 imagined leaks |
| 11 | [The service and its links](11-service-and-links.md) | An API, a one-file database, and the evidence behind each answer |

New pages start from [`TEMPLATE.md`](TEMPLATE.md). Words and symbols with one fixed meaning are in [`GLOSSARY.md`](../GLOSSARY.md).
