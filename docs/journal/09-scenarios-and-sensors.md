# 09 · The pretend world: scenarios and sensors

Day 2, Tuesday 22 December 2026.

## What we are doing

Find a leak with as few readings as possible. To check a finder we need worlds where we know the answer, and a finder that only sees what a real sensor would give it.

![Scenario to reading](figures/35-scenario-to-reading.svg)

## Scenarios

- A **scenario** is one pretend world drawn from one seed: leak position, strength and wind. `make_scenario(seed)` draws it instantly (no solver run) with its own generator, so seed 49 is always the same world whatever ran before.
- The `Scenario` record is frozen and **is the hidden truth**. Nothing guards it by name: it is guarded because the finder is never handed it.
- Ranges (level 1): leak x, y in 0.2–0.8, strength 0.5–2, wind 0.3–0.6 in any direction, $D = 0.004$, run to $t = 5$.
- **Why 5 time units:** a throwaway check showed the map settles in about the time the wind takes to cross the site. At wind 0.2 it was still changing 5% between $t = 5$ and 6, so the slowest wind was raised to 0.3. A settled map means readings can come in any order, so the sensors need no clock.
- Seed 49 turned out to be a hard case: leak at (0.24, 0.45), wind blowing left, plume mostly off site.
- Train / validation / test / hard seed blocks wait until day 4, when training data is first made.

## Sensors (named `Platform` until 22 Dec)

The name changed because, in robotics, a platform is the vehicle; the class hands out sensor readings.

- `sensors.gas(x, y)`: the gas at that spot, plus noise; sometimes `None`. Think of one sensor moved spot to spot by a drone.
- `sensors.mast_wind()`: speed and direction at one fixed spot, about 5% and 5° off.
- `Sensors` is a `Protocol`: anything with these two methods counts, so a drone or recorded data can replace `SimSensors` later.

### A reading, step by step

A reading $y$ is the true gas $\mu$ at the sensor plus noise that grows with the gas:

```math
\LARGE
y \;=\; \mu + \epsilon, \qquad \epsilon \sim \mathcal{N}(0,\, \sigma^2), \qquad \sigma \;=\; 0.1\, \mu + 0.5
```

The true gas blends the 4 nearest cells with the shares $w_k$ from [page 08](08-leak-source.md):

```math
\LARGE
\mu \;=\; \sum_{k=1}^{4} w_k\, c_k
```

| Step | Code | Example |
|---|---|---|
| true gas at the spot: blend the 4 nearest cells | `read_at(truth, x, y, dx)` | $0.28 \times 10 + 0.12 \times 4 + 0.42 \times 8 + 0.18 \times 2 = 7.0$ |
| add noise, spread 10% of the value + 0.5 | `true + rng.gauss(0, 0.1*true + 0.5)` | 60 reads about $60 \pm 6.5$; 0 reads $0 \pm 0.5$ |
| sometimes fail | `if rng.random() < fail_rate: return None` | 1 in 10 by default |

`read_at` and `leak_source` share one function, `share_weights`: the leak spreads gas out with the 4 shares, a reading gathers it back with the same shares.

**Why 0.5:** at $t = 5$ the median peak is 64 and 16% of the site reads above 0.5, so 0.5 acts like a detection limit, about 1.5% of a typical peak.

**Why the failure rate is a setting:** a search found no published dropout rate for drone gas sensors. Real problems reported are gaps between readings, weak or shifting wind, and sensor drift. So 10% is an assumption, and the finder will be tested at 0%, 10% and 20%.

## Tests (written first, then seen to fail)

| Test | Result |
|---|---|
| `read_at` hand example | 7.0 |
| Same seed, same scenario; different seeds differ; other random draws don't change it | pass |
| 1,000 seeds stay in range; wind covers all directions | pass |
| Scenario can't be changed | pass |
| `simulate` gives one settled 64 × 64 map, nothing negative | peak 40.9 for seed 49, 0.11 s |
| Perfect sensor (no noise, no failures) reads exactly the true gas | pass |
| Noise spread matches 10% + 0.5 over 4,000 readings | within 5% |
| About 1 in 10 readings fail | inside 8.5% to 11.5% |
| Same scenario, same readings; off-site refused; mast wind close | pass |

Mutation checks: dropping the 10% part of the noise, and halving the failure rate, were each caught by their test.

## Interview lines (draft)

- "The evaluation harness hands ground truth only to the simulator and the scorer; the estimator's signature takes a sensors object, so it can't see the answer even by mistake."
- "Sensing and emission share one bilinear kernel, so the forward model and the observation model are consistent and smooth in position."
- "Where I couldn't source a parameter, I made it a setting and planned a sensitivity sweep instead of claiming one realistic value."

## Predictions

| Question | Ayush's guess | What happened | Why |
|---|---|---|---|
| | | | |
