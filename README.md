<!-- LOGO PLACEHOLDER: add docs/assets/logo.svg when the design is decided, then uncomment:
<p align="center"><img src="docs/assets/logo.svg" alt="AETHER logo" width="140"></p>
-->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img alt="AETHER" src="docs/assets/banner-light.svg" width="100%">
</picture>

<p align="center">
  <img alt="Status" src="https://img.shields.io/badge/status-in%20development-111316?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/python-3.12-111316?style=flat-square&logo=python&logoColor=white">
  <img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-2.x-111316?style=flat-square&logo=pytorch&logoColor=white">
  <img alt="Tests" src="https://img.shields.io/badge/tests-54%20passing-111316?style=flat-square">
  <img alt="Ruff" src="https://img.shields.io/badge/code%20style-ruff-111316?style=flat-square">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-111316?style=flat-square"></a>
  <!-- CI BADGE PLACEHOLDER: add once a GitHub Actions workflow exists -->
</p>

<p align="center">
  <a href="#how-it-works">System</a> ·
  <a href="#quickstart">Quickstart</a> ·
  <a href="#progress">Progress</a> ·
  <a href="#results-so-far">Results</a> ·
  <a href="docs/journal/">Learning journal</a> ·
  <a href="docs/PRODUCT.md">Product</a> ·
  <a href="docs/PLAN.md">Plan</a>
</p>


> [!NOTE]
> **Research prototype, simulation only.** A two-week build (21 Dec 2026 to 3 Jan 2027). It does not find real gas leaks and is not drone-ready. Every number below comes from a test or a recorded result, stated with its limits.

<br>

<table>
<tr>
<td width="33%" valign="top">

<sub>SIMULATE · BUILT</sub><br>
**Gas transport solver**<br>
Batched PyTorch solver for wind and mixing on a 64 × 64 site. Within 1% of an exact solution.

</td>
<td width="33%" valign="top">

<sub>INFER · BASELINE BUILT</sub><br>
**Source estimate**<br>
A probability map of the source location from a few noisy, sometimes missing readings.

</td>
<td width="33%" valign="top">

<sub>DECIDE · PLANNED</sub><br>
**Measurement planning**<br>
Where to measure next, accounting for travel distance and when to stop.

</td>
</tr>
</table>

An LLM operator layer turns plain-English requests into typed tool calls and explains results with sources. It never solves the physics, invents uncertainty or picks measurements, and the system runs identically with it switched off.

**Headline question.** When the wind keeps changing and is measured at only one point, can a learned model find the source in fewer readings than the classical method? The answer is open; a clear negative, with reasons, counts as a result.

<br>

<sub>01 — SYSTEM</sub>

## How it works

```mermaid
flowchart LR
    subgraph hidden["Hidden truth · evaluation only"]
        SIM["Simulator<br/>scenario → gas over time"]
    end
    PLAT["Sensors<br/>gas reading at a spot"]
    EST["Estimator<br/>readings → source + uncertainty"]
    POL["Policy<br/>next measurement"]
    FC["Forecaster<br/>gas over the next minutes"]
    INV[("Investigation<br/>readings, decisions, results")]
    LLM["LLM operator<br/>typed tools only"]

    SIM -- "noisy reading only" --> PLAT
    PLAT --> EST --> POL --> PLAT
    EST --> FC
    EST --> INV
    POL --> INV
    LLM <--> INV

    classDef built fill:#111316,stroke:#111316,color:#FFFFFF
    classDef next fill:#FFFFFF,stroke:#E4501A,color:#111316,stroke-width:2px
    classDef planned fill:#FFFFFF,stroke:#9AA0A6,color:#5F6368,stroke-dasharray:4 3
    class SIM,PLAT,EST built
    class INV next
    class POL,FC,LLM planned
    style hidden fill:transparent,stroke:#9AA0A6,stroke-dasharray:2 2
```

<sub>Solid: built. Orange outline: next. Dashed: planned. Each box is a fixed interface, so the simulator can be replaced by recorded data or a drone without touching the rest.</sub>

<details>
<summary><b>Inside the solver</b></summary>
<br>

The gas equation, $\partial c/\partial t = -\mathbf{u}\cdot\nabla c + D\nabla^2 c + S$, is solved as bookkeeping on cell borders: what leaves one cell arrives in the next, so gas is lost only at the edges of the site.

| Component | Function | Method |
|---|---|---|
| Mixing | `diffusion_rate` | Finite-volume flux, Fick's law |
| Wind | `wind_rate` | Upwind flux with a van Leer limited correction; never negative, little smearing |
| Time step | `step` | Dimensional splitting: x, then y (order alternates), then mixing |
| Step size | `safe_dt` | 80% of the tightest stability limit |
| Integration | `run` | Batched over `(B, 64, 64)`, many candidate sources at once |

<p align="center"><img src="docs/journal/figures/33-two-passes.svg" alt="Two passes stop a cell being overdrawn" width="560"></p>

Write-ups: [mixing](docs/journal/05-diffusion-solver.md) · [wind](docs/journal/06-wind-solver.md) · [time stepping](docs/journal/07-time-stepping.md)

</details>

<br>

<sub>02 — USE</sub>

## Quickstart

```bash
git clone https://github.com/ayuuushhh/aether.git && cd aether
conda env create -f environment.yml
conda activate aether
pytest                                # 54 tests
python -m aether.evaluate --scenarios 5   # find 5 hidden leaks
```

```python
import torch
from aether.solver import run

c = torch.zeros(1, 64, 64)                       # one gas map, (B, H, W)
c[0, 28:36, 10:18] = 1.0                         # a square puff of gas
c = run(c, ux=0.5, uy=0.0, D=0.004, dx=1 / 64, t_end=1.0)
print(c.shape, f"peak {c.max():.3f}")            # torch.Size([1, 64, 64]) peak 0.259
```

<!-- DEMO PLACEHOLDER: recording of a full investigation, once the web app exists (day 13–14). -->

<br>

<sub>03 — STATUS</sub>

## Progress

**Day 3 of 14.** Live state, decisions and the daily log: [`docs/PROGRESS.md`](docs/PROGRESS.md).

| Build | Scope | Hours | Status |
|---|---|---:|---|
| B1 | Simulator, source inference, first service | 12 | **In progress** · solver and Bayesian source finder built; service next |
| B2 | Shared encoder | 4 | Planned |
| B3 | Fusion, hybrid source finder | 6 | Planned |
| B4 | Field generator: diffusion, flow matching | 6 | Planned |
| B5 | Forecaster: neural operator | 9 | Planned |
| B6 | Sensing policy with travel cost | 11 | Planned |
| B7 | Distil, quantise, serve | 5 | Planned |
| B8 | LLM operator: agent, tools, ontology, RAG | 18 | Planned |

<details>
<summary><b>Schedule</b></summary>
<br>

```mermaid
gantt
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Science
    B1 Physics and inference   :active, b1, 2026-12-21, 3d
    B5 Forecaster              :b5, 2026-12-24, 4d
    B4 Field generator         :b4, 2026-12-26, 1d
    B2 Shared encoder          :b2, 2026-12-27, 1d
    B3 Fusion and hybrid       :b3, 2026-12-28, 4d
    B6 Sensing policy          :b6, 2026-12-29, 2d
    section Systems
    B8 LLM operator layer      :b8, 2026-12-23, 10d
    B7 Shrink and serve        :b7, 2027-01-02, 1d
    section Write-up
    Demo and deliverables      :w, 2027-01-02, 2d
```

</details>

<details>
<summary><b>Checkpoints and definition of done</b></summary>
<br>

- [ ] **Checkpoint A** · day 3 · one request in, a source estimate with uncertainty out, saved with its links
- [ ] **Checkpoint B** · day 8 · first answer to the headline question; the agent runs one investigation
- [ ] **Checkpoint C** · day 12 · identical results with the LLM swapped out; eval scores recorded
- [x] Solver passes its checks against known answers
- [ ] A fresh clone runs the full demo on an unseen scenario
- [ ] Readings needed reported for every strategy over the full test set, whoever wins
- [ ] 90% intervals contain the truth about 90% of the time, or the gap is reported
- [ ] Hidden truth appears only in the labelled evaluation view

Full list: [`docs/PRODUCT.md`](docs/PRODUCT.md#done-means-all-of-these-are-true)

</details>

<br>

<sub>04 — EVIDENCE</sub>

## Results so far

| Check | Result | Limits |
|---|---|---|
| Round blob, wind and mixing, vs exact solution | **0.73%** error, wind aligned · **0.95%**, diagonal | Steady wind, no source term |
| Smearing: smooth bump carried 40 cells | Upwind **64%** off → limited **13.5%** | 1D, one profile |
| Positivity in diagonal wind | Unsplit: min −0.40 · split: **never negative** | One initial shape |
| Time step at 80% vs 100% of the limit | Same accuracy (0.73% vs 0.72%); 80% kept as margin | 110% diverges |
| Bayesian source finder, 20 even readings, within 5% of site width | **18 to 22 of 30** (two noise draws); picking the highest reading: 2 of 30 | 30 development scenarios, steady wind, same equations make and solve the data |
| Readings needed to find 80% of leaks | About **30** on an even grid (24 of 30) | Same as above |
| Do its 90% intervals hold the truth? | 52 to 54 of 60 with 20 readings, but **42 of 60** with 30: overconfident | Wind error is probably part of the cause |

<p align="center"><img src="docs/journal/figures/31-smearing-fix.svg" alt="Upwind smears a moving bump; the limited correction keeps its shape" width="600"></p>

Notebooks with every plot and mistake: [`notebooks/`](notebooks/README.md). Earlier feasibility checks, each with its limits: [`docs/PROGRESS.md`](docs/PROGRESS.md#evidence-so-far).

<br>

<sub>05 — NOTES</sub>

## Learning journal

Each concept gets a plain-English page: diagrams, worked numbers, the tests, and what went wrong.

| | Page | Covers |
|---|---|---|
| 00 | [The ropes](docs/journal/00-ropes.md) | How production systems are built around code like this |
| 01 | [The gas equation](docs/journal/01-advection-diffusion.md) | Each term in plain words |
| 02 | [Forward Euler and stability](docs/journal/02-forward-euler-and-stability.md) | When a time step is too big |
| 03 | [Solver design](docs/journal/03-solver-design.md) | Five design choices and why |
| 04 | [Source finder setup](docs/journal/04-leak-finder-setup.md) | Forward vs inverse problems |
| 05 | [Solver: mixing](docs/journal/05-diffusion-solver.md) | Flux, borders and edges |
| 06 | [Solver: wind](docs/journal/06-wind-solver.md) | Upwind, smearing, the limited correction |
| 07 | [Solver: time stepping](docs/journal/07-time-stepping.md) | Stability and dimensional splitting |
| 08 | [The leak](docs/journal/08-leak-source.md) | Adding a source, shared between cells |
| 09 | [Scenarios and sensors](docs/journal/09-scenarios-and-sensors.md) | The pretend world and what a method may see |
| 10 | [Bayesian leak finder](docs/journal/10-bayesian-leak-finder.md) | Matching readings to 576 imagined leaks |

Fixed vocabulary: [`docs/GLOSSARY.md`](docs/GLOSSARY.md).

<br>

<sub>06 — CODE</sub>

## Repository

```text
aether/
├── src/aether/
│   ├── solver.py        gas solver: mixing, wind, time stepping
│   ├── scenarios.py     hidden worlds, one per seed
│   ├── sensors.py       the only way a method sees the world
│   ├── finder.py        Bayesian source finder
│   ├── evaluate.py      scoring against the hidden truth
│   ├── sweep.py         stress test for the finder
│   └── seed.py          one base seed for everything: 42
├── notebooks/           one per experiment: question, answer, limits
├── tests/               written before the code where the answer is known
├── scripts/             figure generation (README banner)
├── docs/
│   ├── PRODUCT.md       definition of done, the demo
│   ├── PLAN.md          schedule, fixed interfaces, cut order
│   ├── PROGRESS.md      live state, decisions, evidence, daily log
│   ├── ARCHITECTURE.md  each piece, its interface, its real-world version
│   ├── EVALUATION.md    scenario sets, metrics, fairness rules
│   ├── LLM_LAYER.md     ontology, tools, agent, RAG (draft)
│   ├── CURRICULUM.md    29 concepts: depth, status, authorship
│   ├── GLOSSARY.md
│   └── journal/         one page per concept, with figures
└── AETHER_SPEC.md       original charter
```

<details>
<summary><b>Engineering principles</b></summary>
<br>

- **Test first** where the answer is known: core algorithms and interfaces.
- **Baseline first:** a model replaces the incumbent only by passing the same held-out tests behind the same interface.
- **Reproducible:** every seed derives from 42 through `aether.seed`.
- **Separated truth:** ground truth never reaches a model or agent; it lives in separate storage and appears only in labelled evaluation views.
- **Honest authorship:** code is written with an AI pair (Claude Code); who wrote what is recorded per concept in [`docs/CURRICULUM.md`](docs/CURRICULUM.md).

</details>

<br>

<sub>07 — NEXT</sub>

## Beyond the prototype

Recorded real gas data, then a drone simulator with flight and battery limits, then supervised trials. A C++ core for the solver and edge inference only if profiling justifies it. See [`docs/PLAN.md`](docs/PLAN.md#after-the-two-weeks).

<br>

---

<sub>MIT License · [LICENSE](LICENSE)</sub>

<!-- LINKS PLACEHOLDER: technical write-up, demo video, blog post (day 14) -->
