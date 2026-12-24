<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img alt="AETHER: leak source localisation under uncertainty" src="docs/assets/banner-light.svg" width="100%">
</picture>

## Find the source. Know how sure you are.

AETHER takes a handful of noisy gas readings and returns the location of the leak, with a measure of confidence in the answer. It is being built as the decision layer for drones and mobile sensors: read the evidence, locate the source, choose where to measure next.

AETHER is a research prototype. Every result here comes from simulation; it has not been tested on real gas or flown on a drone.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/localisation-dark.svg">
  <img alt="One simulated site: the true gas field and source, 25 sensor readings, and the gas field and source reconstructed from those readings" src="docs/assets/localisation-light.svg" width="100%">
</picture>

**From 25 readings to a source.** AETHER sees only the readings in the middle panel and one wind measurement. From those it rebuilds the gas field and places the source 2.9% of the site width from the truth, inside the 5% target. This site was chosen as the middle result of the first 30 tested, not the best one. Across 300 sites, the median error from 25 readings is 3.7%.

<br>

## What AETHER does

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/system-dark.svg">
  <img alt="Transport model: predicts where gas travels under wind and mixing, for hundreds of possible sources at once; within 1% of an exact solution. Source inference: turns a few noisy readings into a source location with a measure of confidence; tested on 300 simulated sites. Measurement planning: chooses where to measure next, trading what it would learn against the distance to get there; planned." src="docs/assets/system-light.svg" width="100%">
</picture>

**The Aether agent** (planned). Ask in plain English: *"Find the leak in Zone B with 20 readings."* The agent runs the investigation, explains the answer and shows the readings behind it. Every number comes from the physics and inference models, never from the language model, and AETHER works in full without the agent.

<br>

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img alt="System architecture. Built: the simulator, whose true source is withheld from inference; the sensors; source inference; and the investigation record. Planned: measurement planning, which sends the next position back to the sensors; the forecast; and the Aether agent" src="docs/assets/architecture-light.svg" width="100%">
</picture>

Solid outlines are built; dashed outlines are planned. Every part sits behind a fixed interface, designed so that recorded data or a live drone can take the simulator's place without changing the rest.

<br>

## The science

AETHER combines a conservative transport solver with Bayesian inference. Both are written from first principles and tested against known answers.

### Gas transport

Gas concentration $c$ is carried by the wind $𝐮$, spreads at rate $D$ and is fed by the source $S$:

```math
\LARGE
\frac{\partial c}{\partial t} \;=\; -\,\nabla \cdot ( 𝐮\, c ) \;+\; D\, \nabla^2 c \;+\; S
```

The solver tracks the gas crossing every border between cells. What leaves one cell enters the next, so moving gas never creates or destroys any. Along one direction:

```math
\LARGE
c_i^{\,n+1} \;=\; c_i^{\,n} \;-\; \frac{\Delta t}{\Delta x} ( F_{i+1/2} - F_{i-1/2} )
```

A van Leer limited flux keeps plumes sharp. For wind blowing towards increasing $i$:

```math
\LARGE
F_{i+1/2} \;=\; u\, c_i \;+\; u\, ( 1 - C )\, \frac{a\, b}{a + b}
```

Here $a = c_i - c_{i-1}$ and $b = c_{i+1} - c_i$ are the steps on either side of the cell, and $C$ is how many cells the gas moves in one time step:

```math
\LARGE
C \;=\; \frac{u\, \Delta t}{\Delta x}
```

The second term applies only where $a$ and $b$ have the same sign. Elsewhere it is zero, which stops false peaks and gas below zero.

### Source inference

Each candidate source has a position $𝐱_s$ and a strength $q$. AETHER weighs 9,216 candidates, 576 positions at 16 strengths, against every reading $y_k$:

```math
\LARGE
p( 𝐱_s, q \mid y_{1:n} ) \;\propto\; p( 𝐱_s, q )\, \prod_{k=1}^{n} \frac{1}{\sigma_k}\, e^{-z_k^2 / 2}
```

Here $z_k$ is how far reading $k$ is from the prediction, counted in sensor errors:

```math
\LARGE
z_k \;=\; \frac{y_k - q\, m_k(𝐱_s)}{\sigma_k}
```

$m_k(𝐱_s)$ is the gas the transport model predicts at reading $k$ for a source of strength one. The expected sensor error $\sigma_k$ grows with the signal:

```math
\LARGE
\sigma_k \;=\; 0.1\, q\, m_k(𝐱_s) \;+\; 0.5
```

The answer is the probability-weighted mean position, reported with the range that holds 90% of the probability:

```math
\LARGE
\hat{𝐱}_s \;=\; \sum_{𝐱_s,\, q} 𝐱_s \; p( 𝐱_s, q \mid y_{1:n} )
```

Code: [`solver.py`](src/aether/solver.py) and [`finder.py`](src/aether/finder.py). Step by step: [transport](docs/journal/06-wind-solver.md) and [inference](docs/journal/10-bayesian-leak-finder.md).

<br>

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/results-dark.svg">
  <img alt="9 readings: 21% of sources located, 83% of 90% ranges contain the source; 16 readings: 53% of sources located, 80% of 90% ranges contain the source; 25 readings: 67% of sources located, 70% of 90% ranges contain the source; 36 readings: 79% of sources located, 67% of 90% ranges contain the source; 49 readings: 87% of sources located, 63% of 90% ranges contain the source" src="docs/assets/results-light.svg" width="100%">
</picture>

**Tested on 300 simulated sites.** The line shows all 300; the faint dots are five independent runs of 60 sites, each with its own sources, wind and sensor noise. A reading is one gas measurement at one spot; 25 readings means 25 spots on an even 5 × 5 grid across the site.

- **More evidence, better answers.** AETHER locates 67% of sources from 25 readings and 87% from 49. Located means within 5% of the site width.
- **Built for imperfect sensors.** One reading in ten fails, and the wind measurement is about 5% and 5° off.
- **Where we are improving.** The 90% ranges should contain the source 90% of the time. They do so 83% of the time at 9 readings and 63% at 49, because the ranges narrow faster than the estimate improves. AETHER is currently more confident than it should be.

**This is the baseline to beat.** Here the sensor follows a fixed, even grid, and reaching 80% takes about 36 to 42 readings. Measurement planning (planned) will choose each next spot from what the readings so far have shown, aiming for the same accuracy with fewer.

| Transport model check | Result |
|---|---|
| Error against an exact solution, wind and mixing | **0.73%** along the grid, **0.95%** diagonal |
| Shape error after a plume travels 40 cells (1D) | **13.5%**, against 64% for the basic upwind method |
| Gas below zero in diagonal wind | **None** in the case tested |

Every number traces to a [notebook](notebooks/README.md) or a test.

<br>

## Get started

```bash
git clone https://github.com/ayuuushhh/aether.git && cd aether
conda env create -f environment.yml
conda activate aether
python -m aether.evaluate --scenarios 5   # find five hidden leaks
python -m aether.service                  # AETHER as a local API: http://127.0.0.1:8000/docs
```

The API saves every estimate with the readings that produced it. Or call AETHER from Python:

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

| Stage | What it brings |
|---|---|
| **Available now** | Transport model, simulated sensors, source inference, local API with a record of every estimate |
| **Next** | Gradients through the solver, a physics-informed neural network, changing wind and obstacles |
| **Planned** | Gas forecasting, camera and sensor fusion, measurement planning, the Aether agent |
| **Beyond the prototype** | Recorded real gas data, drone simulation with flight and battery limits, supervised trials |

**The question we are testing next.** When the wind keeps changing and is measured at only one point, can a learned model find the source in fewer readings than the classical method above? We will publish the answer either way.

<br>

## Explore the project

| Page | What you will find |
|---|---|
| [Product](docs/PRODUCT.md) | What AETHER is for, and what finished means |
| [Architecture](docs/ARCHITECTURE.md) | Each part, its interface and its real-world equivalent |
| [Experiments](notebooks/README.md) | Every question asked, with code, results and limits |
| [Learning journal](docs/journal/README.md) | The ideas behind AETHER, explained in plain English |
| [Plan](docs/PLAN.md) and [progress](docs/PROGRESS.md) | The 14-day build, its decisions and the daily log |
| [Brand guide](docs/BRAND.md) | How AETHER looks and sounds |

AETHER is directed and reviewed by Ayush Kumar and written with Claude Code. [Who did what](docs/CURRICULUM.md) is recorded for each concept.

Released under the [MIT License](LICENSE).
