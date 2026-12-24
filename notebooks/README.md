# Experiments

Every experiment in AETHER, newest last. Each notebook opens with its question and short answer, and has its plots saved inside, so it can be read on GitHub without running anything.

| # | Question | Short answer | Date |
|---|---|---|---|
| [01](01-leak-finder.ipynb) | Can a classical Bayesian method find a leak from 20 evenly spread readings? | 22 of 30 found within 5% of the site width (18 on a second try with fresh noise, see 02); small wind errors did not change that. Picking the highest reading found only 2 | 22 Dec 2026 |
| [02](02-finder-stress-test.ipynb) | How many readings does the finder need, and what breaks it? | About 36 to 42 to find 80% of leaks (300 sites; the first 30 sites suggested 25 to 30, which was luck). Its 90% ranges are too narrow. More failures or a wrong noise belief cost only a few leaks, but with 30 or more readings it is too sure of itself | 23 Dec 2026 |
| [03](03-baseline-service.ipynb) | Does the service give the same answer as the finder, and is keeping the maps worth it? | Same answer, 5 of 5. A new wind takes about 5 s, the same wind again under 0.1 s | 23 Dec 2026 |

Raw results are in [`results/`](results/). To run a notebook, use the `aether` environment (`environment.yml`).

## Earlier checks without a notebook

These ran on 21 and 22 December, before this rule. Their numbers and limits are in [`PROGRESS.md`](../docs/PROGRESS.md) under "Evidence so far", but their code was not kept. Treat them as notes, and redo any that a later claim depends on.

- Guided against even and random readings (96%, 46% and 33% found)
- How long 1,000 leaks take to solve
- How much changing wind hurts a classical method
- Smearing in one dimension: the repo code later gave the same 13.5%
- Safe time step and scenario ranges: run with the repo solver, scripts not kept. (Leak finder cost was redone in notebook 01.)
