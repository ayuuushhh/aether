<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img alt="AETHER: leak source localisation under uncertainty" src="docs/assets/banner-light.svg" width="100%">
</picture>

## Gas leak localisation from sparse sensor readings

AETHER solves an inverse problem: given sparse, noisy concentration readings and a single wind measurement, infer the position and strength of an unknown gas source and quantify the uncertainty in that estimate. It couples a conservative advection-diffusion solver with Bayesian inference, and is being developed as the perception and decision layer for autonomous mobile sensing.

AETHER is a research prototype in active development; this page describes its current state. All results are from simulation, with no validation on field data or flight hardware.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/localisation-dark.svg">
  <img alt="One simulated site: the true gas field and source, 25 sensor readings, and the gas field and source reconstructed from those readings" src="docs/assets/localisation-light.svg" width="100%">
</picture>

**Reconstruction from 25 readings.** Inference receives only the readings in the centre panel and one wind measurement. The posterior mean lies 2.9% of the site width from the true source, within the 5% tolerance. The case shown is the median of the first 30 evaluated; over 300 sites, the median localisation error at 25 readings is 3.7%.

<br>

## Capabilities

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/system-dark.svg">
  <img alt="Transport model: Finite-volume advection-diffusion solver, batched over hundreds of candidate sources. Under 1% error on an exact solution. Source inference: Bayesian inversion of sparse, noisy readings: a posterior over source position and strength. Evaluated on 300 simulated sites. Measurement planning: Sequential choice of measurement locations, trading information gained against travel distance. Planned." src="docs/assets/system-light.svg" width="100%">
</picture>

**The Aether agent** (planned) is a natural-language interface to the system. It translates a request such as *"Localise the leak in Zone B within 20 readings"* into calls to the solver and inference engine, and returns the estimate with its supporting measurements. All quantities originate in the physical and statistical models; the language model generates none, and the system operates fully without it.

<br>

## System architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img alt="System architecture. Built: the simulator, whose true source is withheld from inference; the sensors; source inference; and the investigation record. Planned: measurement planning, which sends the next position back to the sensors; the forecast; and the Aether agent" src="docs/assets/architecture-light.svg" width="100%">
</picture>

Solid outlines denote implemented components; dashed outlines denote planned ones. Components communicate through fixed interfaces, designed so that recorded data or a live platform can replace the simulator without changes to inference. The true source state is withheld from inference throughout.

<br>

## Methods

The forward model is a conservative finite-volume solver; the inverse problem is solved by Bayesian inference over a discrete set of candidate sources. Both are implemented directly in PyTorch and verified against analytical or hand-computed solutions.

### Forward model

The concentration field $c$ obeys the advection-diffusion equation, with wind velocity $𝐮$, diffusivity $D$ and source term $S$:

```math
\LARGE
\frac{\partial c}{\partial t} \;=\; -\,\nabla \cdot ( 𝐮\, c ) \;+\; D\, \nabla^2 c \;+\; S
```

The equation is discretised in flux form on a 64 × 64 staggered grid. The flux leaving one cell enters its neighbour, so transport conserves mass exactly in the interior. In one dimension:

```math
\LARGE
c_i^{\,n+1} \;=\; c_i^{\,n} \;-\; \frac{\Delta t}{\Delta x} ( F_{i+1/2} - F_{i-1/2} )
```

Advective fluxes use a van Leer limiter with a time-step correction, which reduces numerical diffusion relative to first-order upwinding. For $u > 0$:

```math
\LARGE
F_{i+1/2} \;=\; u\, c_i \;+\; u\, ( 1 - C )\, \frac{a\, b}{a + b}
```

Here $a = c_i - c_{i-1}$ and $b = c_{i+1} - c_i$ are the adjacent concentration differences and $C$ is the Courant number:

```math
\LARGE
C \;=\; \frac{u\, \Delta t}{\Delta x}
```

The correction term is set to zero where $a$ and $b$ differ in sign, which suppresses spurious extrema. The two advection directions are split and their order alternates each step; the time step is 80% of the stability limit.

### Inverse problem

The posterior over source position $𝐱_s$ and strength $q$ is evaluated on a grid of 9,216 hypotheses (576 positions, 16 strengths) with a uniform prior, given readings $y_1, \dots, y_n$:

```math
\LARGE
p( 𝐱_s, q \mid y_{1:n} ) \;\propto\; p( 𝐱_s, q )\, \prod_{k=1}^{n} \frac{1}{\sigma_k}\, e^{-z_k^2 / 2}
```

where $z_k$ is the standardised residual of reading $k$:

```math
\LARGE
z_k \;=\; \frac{y_k - q\, m_k(𝐱_s)}{\sigma_k}
```

The unit-strength response $m_k(𝐱_s)$ comes from the forward model. Concentration is linear in $q$, so one solve per position covers all strengths. The noise model is heteroscedastic:

```math
\LARGE
\sigma_k \;=\; 0.1\, q\, m_k(𝐱_s) \;+\; 0.5
```

The point estimate is the posterior mean, reported with 90% credible intervals on each coordinate:

```math
\LARGE
\hat{𝐱}_s \;=\; \sum_{𝐱_s,\, q} 𝐱_s \; p( 𝐱_s, q \mid y_{1:n} )
```

Implementation: [`solver.py`](src/aether/solver.py) and [`finder.py`](src/aether/finder.py). Derivations: [transport](docs/journal/06-wind-solver.md) and [inference](docs/journal/10-bayesian-leak-finder.md).

<br>

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/results-dark.svg">
  <img alt="9 readings: 21% of sources localised, 83% coverage of 90% credible intervals; 16 readings: 53% of sources localised, 80% coverage of 90% credible intervals; 25 readings: 67% of sources localised, 70% coverage of 90% credible intervals; 36 readings: 79% of sources localised, 67% coverage of 90% credible intervals; 49 readings: 87% of sources localised, 63% coverage of 90% credible intervals" src="docs/assets/results-light.svg" width="100%">
</picture>

Performance was evaluated on 300 simulated sites in five independent runs of 60, each with its own sources, wind and sensor noise. Lines show the pooled result; faint markers show individual runs. Each reading is one measurement at one location on a uniform grid. Readings fail with probability 0.1, and the wind measurement carries errors of about 5% in speed and 5° in direction.

- **Localisation.** A source counts as localised when the estimate lies within 5% of the site width. The rate rises from 21% at 9 readings to 67% at 25 and 87% at 49.
- **Sample efficiency.** The primary metric is the number of readings required to localise 80% of sources. The uniform grid requires approximately 36 to 42. Adaptive measurement planning (planned) aims to reduce this.
- **Calibration.** The posterior is overconfident: empirical coverage of the 90% credible intervals falls from 83% at 9 readings to 63% at 49, as the intervals contract faster than the error. Treating the measured wind as exact is a probable contributor.

| Forward-model verification | Result |
|---|---|
| Error against the analytical solution, advection and diffusion | **0.73%** grid-aligned wind, **0.95%** diagonal wind |
| Shape error after advection over 40 cells (1D) | **13.5%**, against 64% for first-order upwind |
| Negative concentrations under diagonal wind | **None** in the case tested |

All figures are reproducible from the [experiment notebooks](notebooks/README.md) or the test suite.

<br>

## Get started

```bash
git clone https://github.com/ayuuushhh/aether.git && cd aether
conda env create -f environment.yml
conda activate aether
python -m aether.evaluate --scenarios 5   # localise five simulated sources
python -m aether.service                  # local inference API: http://127.0.0.1:8000/docs
```

The API records each estimate with the readings that produced it. The inference engine can also be called directly:

```python
from aether.finder import BayesFinder

finder = BayesFinder(wind=(0.45, 0.0))
for x, y, gas in [(0.3, 0.5, 0.1), (0.5, 0.5, 12.4), (0.7, 0.5, 8.9), (0.7, 0.3, 0.4)]:
    finder.update(x, y, gas)

leak = finder.estimate()
print(f"Source near ({leak.x:.2f}, {leak.y:.2f})")          # Source near (0.40, 0.51)
print(f"90% range across: {leak.x_range[0]:.2f} to {leak.x_range[1]:.2f}")  # 0.33 to 0.51
```

<br>

## Roadmap

| Stage | Scope |
|---|---|
| **Implemented** | Finite-volume solver, simulated sensors, Bayesian source inference, local API with estimate provenance |
| **Next** | Differentiation through the solver, a physics-informed neural network, unsteady wind and obstacles |
| **Planned** | Learned plume forecasting, camera and sensor fusion, adaptive measurement planning, the Aether agent |
| **Beyond the prototype** | Recorded field data, flight simulation with endurance constraints, supervised trials |

**Open research question.** Under unsteady wind observed at a single point, can a learned model localise the source with greater sample efficiency than the classical Bayesian method? The result will be reported whichever way it falls.

<br>

## Documentation

| Document | Contents |
|---|---|
| [Product requirements](docs/PRODUCT.md) | Intended use, requirements with verification, acceptance criteria |
| [Software architecture](docs/ARCHITECTURE.md) | Component, runtime, data and deployment views, interfaces, failure modes |
| [Evaluation protocol](docs/EVALUATION.md) | Metrics, comparison rules and threats to validity |
| [Agent design](docs/LLM_LAYER.md) | Ontology, tools, guardrails and evaluation of the planned agent |
| [Experiments](notebooks/README.md) | Experiments with code, results and limitations |
| [Learning journal](docs/journal/README.md) and [notation](docs/GLOSSARY.md#notation) | Derivations, concept notes and symbols |
| [Plan](docs/PLAN.md) and [progress](docs/PROGRESS.md) | Schedule, design decisions and daily log |
| [Brand guide](docs/BRAND.md) | Visual identity and writing style |

AETHER is directed and reviewed by Ayush Kumar and written with Claude Code.

Released under the [MIT License](LICENSE).
