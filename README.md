<!-- LOGO PLACEHOLDER: add docs/assets/logo.svg when the design is decided, then uncomment:
<p align="center"><img src="docs/assets/logo.svg" alt="AETHER logo" width="140"></p>
-->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img alt="AETHER" src="docs/assets/banner-light.svg" width="100%">
</picture>

**AETHER locates the source of a gas leak from sparse, noisy sensor readings and quantifies the uncertainty of its estimate.** It is being developed to select its own measurements, as the decision layer for drones and other mobile sensors.

Research prototype, evaluated in simulation only. It does not find real gas leaks and is not ready for use on a drone.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/localisation-dark.svg">
  <img alt="One simulated site: the true gas field and source, 25 sensor readings, and the gas field and source reconstructed from those readings" src="docs/assets/localisation-light.svg" width="100%">
</picture>

<sub>A median case from 30 simulated sites, each measured at 25 points: the estimate lies 2.9% of the site width from the true source. The dashed circle is the success criterion, 5%. The source was located in 24 of the 30 sites, and in 25 when the sensor noise was redrawn. With 20 readings, 18 to 22 were located.</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/system-dark.svg">
  <img alt="Transport model: predicts how gas disperses from a source under wind and mixing; within 1% of an exact solution. Source inference: determines the source location from the readings and quantifies the remaining uncertainty; evaluated on 30 simulated sites. Measurement planning: will select the next measurement by weighing expected information against distance travelled; not yet implemented." src="docs/assets/system-light.svg" width="100%">
</picture>

**Operator interface (planned).** A language model will translate requests into typed tool calls and report results with their sources. It does not solve the physics, generate numerical results or select measurements, and the system runs without it.

**Research question.** When the wind varies and is measured at a single point, can a learned model locate the source in fewer readings than the classical method? This is unresolved. A negative result, with reasons, is a valid outcome.

<br>

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img alt="System architecture. Built: the simulator, whose true source is withheld from inference; the sensors; source inference; and the investigation record. Planned: measurement planning, which sends the next position back to the sensors; the forecast; and the operator interface" src="docs/assets/architecture-light.svg" width="100%">
</picture>

Solid outlines are built and dashed ones are planned. Each part has a fixed interface, so recorded data or a drone could replace the simulator without changing the rest. [Architecture](docs/ARCHITECTURE.md) lists what each part takes in and gives out.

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

## Quickstart

```bash
git clone https://github.com/ayuuushhh/aether.git && cd aether
conda env create -f environment.yml
conda activate aether
pytest                                # 82 tests
python -m aether.evaluate --scenarios 5   # find 5 hidden leaks
python -m aether.service              # the leak finder as an API: http://127.0.0.1:8000/docs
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

## Progress

End of day 3 of 14 (21 December 2026 to 3 January 2027).

- **Built:** transport model, simulated sensors, Bayesian source inference, and a local service that links each estimate to the readings behind it.
- **Next:** gradients through the solver, then a physics-informed neural network.
- **Planned:** forecasting, sensor fusion, measurement planning and the operator interface.

Current state, decisions and the daily log: [`docs/PROGRESS.md`](docs/PROGRESS.md).

<details>
<summary><b>Builds and schedule</b></summary>
<br>

| Build | Scope | Hours | Status |
|---|---|---:|---|
| B1 | Simulator, source inference, first service | 12 | **In progress** |
| B2 | Shared encoder | 4 | Planned |
| B3 | Fusion, hybrid source finder | 6 | Planned |
| B4 | Field generator: diffusion, flow matching | 6 | Planned |
| B5 | Forecaster: neural operator | 9 | Planned |
| B6 | Sensing policy with travel cost | 11 | Planned |
| B7 | Distil, quantise, serve | 5 | Planned |
| B8 | LLM operator: agent, tools, ontology, RAG | 18 | Planned |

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

- [x] **Checkpoint A** · day 3 · one request in, a source estimate with uncertainty out, saved with its links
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

## Results so far

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/results-dark.svg">
  <img alt="Sources located within 5% of the site width, by number of readings: 23% at 6, 20% at 12, 60% at 20, 83% at 25, 80% at 30, 90% at 42. 90% ranges that contain the true source: 83, 85, 87, 73, 70 and 70%" src="docs/assets/results-light.svg" width="100%">
</picture>

- **Accuracy:** about 25 to 30 evenly spaced readings locate 80% of sources. Choosing the highest reading, the simplest alternative, located 2 of 30 with 20 readings.
- **Uncertainty:** from 25 readings upward the ranges are too narrow, so the method is overconfident. Error in the measured wind probably explains part of this. It is an open problem.
- **Limits:** 30 simulated sites per point, so differences of three or four sites may be chance. Steady wind, and the same equations generate the data and interpret it, which favours the method.

<details>
<summary><b>Transport model checks</b></summary>
<br>

| Check | Result | Limits |
|---|---|---|
| Round blob, wind and mixing, vs exact solution | **0.73%** error, wind aligned · **0.95%**, diagonal | Steady wind, no source term |
| Smearing: smooth bump carried 40 cells | Upwind **64%** off → limited **13.5%** | 1D, one profile |
| Positivity in diagonal wind | Unsplit: min −0.40 · split: **never negative** | One initial shape |
| Time step at 80% vs 100% of the limit | Same accuracy (0.73% vs 0.72%); 80% kept as margin | 110% diverges |

</details>

Notebooks with every plot and mistake: [`notebooks/`](notebooks/README.md). Earlier feasibility checks, each with its limits: [`docs/PROGRESS.md`](docs/PROGRESS.md#evidence-so-far).

<br>

## Learning journal

Each concept gets a plain-English page: diagrams, worked numbers, the tests, and what went wrong.

**[Read the journal](docs/journal/README.md)** · good places to start: [solver, wind](docs/journal/06-wind-solver.md) and [Bayesian leak finder](docs/journal/10-bayesian-leak-finder.md).

Fixed vocabulary: [`docs/GLOSSARY.md`](docs/GLOSSARY.md).

<br>

## Repository

<details>
<summary><b>Folder map</b></summary>
<br>

```text
aether/
├── src/aether/
│   ├── solver.py        gas solver: mixing, wind, time stepping
│   ├── scenarios.py     hidden worlds, one per seed
│   ├── sensors.py       the only way a method sees the world
│   ├── finder.py        Bayesian source finder
│   ├── evaluate.py      scoring against the hidden truth
│   ├── service.py       the source finder as a local API
│   ├── store.py         saves readings, estimates and their links
│   ├── ontology.py      which records and links are allowed
│   ├── sweep.py         stress test for the finder
│   ├── style.py         colours and plot style
│   └── seed.py          one base seed for everything: 42
├── notebooks/           one per experiment: question, answer, limits
├── tests/               written before the code where the answer is known
├── scripts/             README pictures
├── docs/
│   ├── PRODUCT.md       definition of done, the demo
│   ├── PLAN.md          schedule, fixed interfaces, cut order
│   ├── PROGRESS.md      live state, decisions, evidence, daily log
│   ├── ARCHITECTURE.md  each piece, its interface, its real-world version
│   ├── EVALUATION.md    scenario sets, metrics, fairness rules
│   ├── LLM_LAYER.md     ontology, tools, agent, RAG (draft)
│   ├── CURRICULUM.md    29 concepts: depth, status, authorship
│   ├── DESIGN.md        colours, type, tone
│   ├── GLOSSARY.md
│   └── journal/         one page per concept, with figures
└── AETHER_SPEC.md       original charter
```

</details>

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

## Beyond the prototype

Recorded real gas data, then a drone simulator with flight and battery limits, then supervised trials. A C++ core for the solver and edge inference only if profiling justifies it. See [`docs/PLAN.md`](docs/PLAN.md#after-the-two-weeks).

<br>

---

<sub>MIT License · [LICENSE](LICENSE)</sub>

<!-- LINKS PLACEHOLDER: technical write-up, demo video, blog post (day 14) -->
