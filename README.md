<!-- LOGO PLACEHOLDER: add docs/assets/logo.svg when the design is decided, then uncomment:
<p align="center"><img src="docs/assets/logo.svg" alt="AETHER logo" width="140"></p>
-->

<h1 align="center">AETHER</h1>

<p align="center">
  <b>The decision-making brain for physical AI.</b><br>
  It works out what is happening in a physical space, knows how unsure it is,<br>
  and decides where a sensor or drone should look next. First use: finding simulated gas leaks.
</p>

<p align="center">
  <img alt="Status" src="https://img.shields.io/badge/status-in%20development-orange">
  <img alt="Python" src="https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white">
  <img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-2.x-EE4C2C?logo=pytorch&logoColor=white">
  <img alt="Tests" src="https://img.shields.io/badge/tests-17%20passing-2ea44f">
  <img alt="Ruff" src="https://img.shields.io/badge/code%20style-ruff-261230">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <!-- CI BADGE PLACEHOLDER: add once a GitHub Actions workflow exists -->
</p>

<p align="center">
  <a href="#-quickstart">Quickstart</a> ·
  <a href="#-how-it-works">How it works</a> ·
  <a href="#-progress">Progress</a> ·
  <a href="#-results-so-far">Results</a> ·
  <a href="docs/journal/">Learning journal</a> ·
  <a href="docs/PRODUCT.md">Product</a> ·
  <a href="docs/PLAN.md">Plan</a>
</p>

<p align="center">
  <img src="docs/journal/figures/01-plume.svg" alt="A gas plume carried by the wind from a single leak" width="640">
  <br><sub>A single leak, carried by the wind and spread by mixing. AETHER sees only a few noisy readings of this and has to find the leak.</sub>
</p>

> [!NOTE]
> **A two-week learning and research prototype** (21 Dec 2026 to 3 Jan 2027), tested in simulation only.
> It does not find real gas leaks and is not drone-ready. Every claim below is backed by a test or a recorded result, with its limits.

---

## ✨ What it does

<table>
<tr>
<td width="33%" valign="top">

**🌬️ Simulates**<br>
A PyTorch solver for how gas spreads: carried by the wind, mixed, lost at the edges. Runs many possible leaks at once on a 64 × 64 site.

</td>
<td width="33%" valign="top">

**🎯 Infers** <sub>(next)</sub><br>
From a handful of noisy, sometimes missing readings, works out where the leak probably is and how sure it is.

</td>
<td width="33%" valign="top">

**🧭 Decides** <sub>(planned)</sub><br>
Chooses where to measure next, paying for travel distance, and stops when it is sure enough or the budget runs out.

</td>
</tr>
</table>

An LLM operator layer turns plain-English requests into typed tool calls and explains the results with sources. **It never solves the physics, invents uncertainty or picks measurements**: the product works with the LLM switched off.

### The headline question

> When the wind keeps changing and we only measure it at one point, **can a learned model find the leak in fewer readings than the classical method?**

We don't know the answer yet. A clear "no", with reasons, is also a good result.

---

## 🧠 How it works

```mermaid
flowchart LR
    subgraph hidden["🔒 Hidden truth (evaluation only)"]
        SIM["Simulator<br/>scenario → gas over time"]
    end
    PLAT["Platform<br/>go here and measure"]
    EST["Estimator<br/>readings → leak + uncertainty"]
    POL["Policy<br/>where to measure next"]
    FC["Forecaster<br/>where the gas goes next"]
    INV[("Investigation<br/>readings, decisions, results")]
    LLM["LLM operator<br/>typed tools only"]

    SIM -- "noisy reading only" --> PLAT
    PLAT --> EST --> POL --> PLAT
    EST --> FC
    EST --> INV
    POL --> INV
    LLM <--> INV

    classDef built fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef next fill:#FAEEDA,stroke:#BA7517,color:#633806
    classDef planned fill:#F1F1EF,stroke:#878787,color:#444444
    class SIM built
    class PLAT,EST next
    class POL,FC,INV,LLM planned
```

<sub>🟩 built &nbsp; 🟨 next &nbsp; ⬜ planned. Each box is a fixed interface, so the simulator could later be swapped for recorded data or a drone without touching the rest.</sub>

<details>
<summary><b>Inside the solver</b> (click to expand)</summary>
<br>

The gas equation, $\partial c/\partial t = -\mathbf{u}\cdot\nabla c + D\nabla^2 c + S$, is solved as bookkeeping on cell borders: what leaves one cell arrives in the next, so gas is only lost at the edges of the site.

| Piece | Code | What it does |
|---|---|---|
| Mixing | `diffusion_rate` | Gas spreads from full cells to emptier neighbours |
| Wind | `wind_rate` | Upwind flux with a limited (van Leer) correction, so plumes don't smear |
| One time step | `step` | Wind left–right, then up–down (swapping order each step), then mixing |
| Safe step size | `safe_dt` | 80% of the tightest stability limit |
| Many steps | `run` | Steps a whole batch of gas maps, shape `(B, 64, 64)`, to an end time |

<p align="center"><img src="docs/journal/figures/33-two-passes.svg" alt="Two passes stop a cell being overdrawn" width="560"></p>

Full write-ups: [mixing](docs/journal/05-diffusion-solver.md) · [wind](docs/journal/06-wind-solver.md) · [time stepping](docs/journal/07-time-stepping.md)

</details>

---

## 🚀 Quickstart

```bash
git clone https://github.com/ayuuushhh/aether.git && cd aether
conda env create -f environment.yml
conda activate aether
pytest                                # 17 tests
```

Carry a puff of gas with the wind for one second:

```python
import torch
from aether.solver import run

c = torch.zeros(1, 64, 64)                       # one gas map, (B, H, W)
c[0, 28:36, 10:18] = 1.0                         # a square puff of gas
c = run(c, ux=0.5, uy=0.0, D=0.004, dx=1 / 64, t_end=1.0)
print(c.shape, f"peak {c.max():.3f}")            # torch.Size([1, 64, 64]) peak 0.259
```

<!-- DEMO PLACEHOLDER: a GIF of a full investigation goes here once the web app exists (day 13–14). -->

---

## 📈 Progress

**Day 2 of 14 · about 8 of 82 hours used.** Live state, decisions and the daily journal are in [`docs/PROGRESS.md`](docs/PROGRESS.md).

```mermaid
gantt
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Science
    B1 Physics, solver and leak finder   :active, b1, 2026-12-21, 3d
    B5 Forecaster                        :b5, 2026-12-24, 4d
    B4 Field generator                   :b4, 2026-12-26, 1d
    B2 Shared encoder                    :b2, 2026-12-27, 1d
    B3 Fusion and hybrid                 :b3, 2026-12-28, 4d
    B6 Sensing policy                    :b6, 2026-12-29, 2d
    section Applied AI and systems
    B8 LLM operator layer                :b8, 2026-12-23, 10d
    B7 Shrink and serve                  :b7, 2027-01-02, 1d
    section Write-up
    Demo and deliverables                :w, 2027-01-02, 2d
```

| Build | What it is | Hours | Status |
|---|---|---|---|
| **B1** | Simulator, leak finder, first service | 12 | 🟨 solver done and checked; leak, `Platform`, leak finder next |
| **B2** | Shared encoder | 4 | ⬜ |
| **B3** | Fusion, and the hybrid leak finder | 6 | ⬜ |
| **B4** | Field generator (diffusion, flow matching) | 6 | ⬜ |
| **B5** | Forecaster (neural operator) | 9 | ⬜ |
| **B6** | Sensing policy, with travel cost | 11 | ⬜ |
| **B7** | Shrink and serve | 5 | ⬜ |
| **B8** | LLM operator layer (agent, tools, ontology, RAG) | 18 | ⬜ |

<details>
<summary><b>Checkpoints and "done" checklist</b></summary>
<br>

- [ ] **Checkpoint A** (day 3): one request in, a leak estimate with uncertainty out, saved with its links
- [ ] **Checkpoint B** (day 8): first answer to the headline question; the agent runs one investigation
- [ ] **Checkpoint C** (day 12): results identical with the LLM swapped out; eval scores recorded
- [x] The solver passes its checks against known answers
- [ ] A fresh clone runs the whole demo on an unseen scenario
- [ ] The same investigation runs without the LLM, with identical results
- [ ] Readings needed reported for every strategy over the full test set, whoever wins
- [ ] 90% intervals contain the truth about 90% of the time, or we report how far off they are
- [ ] Hidden truth appears only in the labelled evaluation view

Full list: [`docs/PRODUCT.md`](docs/PRODUCT.md#done-means-all-of-these-are-true)

</details>

---

## 🔬 Results so far

| Check | Result | Limits |
|---|---|---|
| Round blob, wind + mixing, against the exact answer | **0.73%** error (wind right), **0.95%** (diagonal) | Steady wind, no leak yet |
| Plume smearing, smooth bump carried 40 cells | Upwind **64%** off → limited correction **13.5%** | 1D, one shape |
| Negative gas in diagonal wind | Moving both directions at once: −0.40 · two passes: **never below 0** | One block shape |
| 80% vs 100% of the safe time step | Same accuracy (0.73% vs 0.72%); 80% kept for margin | 110% blows up |

<p align="center"><img src="docs/journal/figures/31-smearing-fix.svg" alt="Upwind smears a moving bump; the limited correction keeps its shape" width="600"></p>

Earlier throwaway checks (where to measure matters, a timing test, room for a learned model to help) are in [`docs/PROGRESS.md`](docs/PROGRESS.md#evidence-so-far), each with its limits.

---

## 📚 Learning journal

This is also a learning project: every concept gets a plain-English page with diagrams, worked numbers, the tests and what went wrong.

<details>
<summary><b>Pages so far</b></summary>
<br>

| # | Page | |
|---|---|---|
| 00 | [The ropes](docs/journal/00-ropes.md) | How real systems are built around code like this |
| 01 | [The gas equation](docs/journal/01-advection-diffusion.md) | Each term, in plain words |
| 02 | [Forward Euler and blow-up](docs/journal/02-forward-euler-and-stability.md) | When a time step is too big |
| 03 | [Solver design](docs/journal/03-solver-design.md) | The five choices and why |
| 04 | [Leak finder setup](docs/journal/04-leak-finder-setup.md) | Forward vs backward, the pretend world |
| 05 | [Solver: mixing](docs/journal/05-diffusion-solver.md) | Flux, borders and edges |
| 06 | [Solver: wind](docs/journal/06-wind-solver.md) | Upwind, smearing and the limited fix |
| 07 | [Solver: time stepping](docs/journal/07-time-stepping.md) | Safe steps and two-pass wind |

Words with one fixed meaning (border vs edge, flux, gas vs fluid) are in the [glossary](docs/GLOSSARY.md).

</details>

---

## 🗂️ Repository

```text
aether/
├── src/aether/
│   ├── solver.py        # gas solver: mixing, wind, time stepping
│   └── seed.py          # one base seed for everything: 42
├── tests/               # written before the code, where the answer is known
├── docs/
│   ├── PRODUCT.md       # what "done" means, the demo
│   ├── PLAN.md          # 14-day schedule, fixed interfaces, what to cut
│   ├── PROGRESS.md      # live state, decisions, evidence, daily journal
│   ├── EVALUATION.md    # scenario sets, metrics, fairness rules
│   ├── LLM_LAYER.md     # ontology, tools, agent, RAG (draft)
│   ├── CURRICULUM.md    # 29 concepts: depth, status, who wrote what
│   ├── GLOSSARY.md
│   └── journal/         # one page per concept, with figures
└── AETHER_SPEC.md       # the original charter
```

<details>
<summary><b>How this project is run</b></summary>
<br>

- **Test first** where the right answer is known: core algorithms and interfaces.
- **Baseline first:** a new model replaces the old one only by passing the same held-out tests behind the same interface.
- **Seeded:** everything derives from seed 42 through `aether.seed`.
- **Honest authorship:** code is written with an AI pair (Claude Code); who wrote what is tracked per concept in [`docs/CURRICULUM.md`](docs/CURRICULUM.md).
- **Hidden truth** never reaches a model or agent; it lives in separate storage and shows only in labelled evaluation views.

</details>

---

## 🛣️ After the two weeks

Recorded real gas data → a drone simulator with flight and battery limits → supervised trials. Possibly a C++ core for the solver and edge inference, if profiling justifies it. See [`docs/PLAN.md`](docs/PLAN.md#after-the-two-weeks).

## 📄 License

[MIT](LICENSE)

<!-- LINKS PLACEHOLDER: write-up, demo video, blog post, CV/LinkedIn summary (day 14) -->
