# 10 · The Bayesian leak finder

Built Tuesday 22 December 2026, understood and reviewed Wednesday 23 December.

**One line:** imagine a leak in every possible place, work out the gas each would give, and keep the places that agree with the real readings.

## The order of things

![Measure wind, build maps, sweep, compare, answer](figures/36-finder-order.svg)

1. **Measure the wind** once, at the mast.
2. **Build 576 gas maps.** One per guessed spot: "if the leak were here, where would this wind carry the gas?"
3. **Sweep the real site once.** The sensor visits 20 stops and brings back 20 numbers.
4. **Compare** those 20 numbers with the same 20 places on every map.
5. **Answer:** where the best-matching maps had their leaks.

Steps 2 and 3 could swap. The maps never use the gas readings.

## Two sets of points, easy to mix up

| | 576 spots | 20 stops |
|---|---|---|
| What | Places the leak **might be** | Places the sensor **really goes** |
| Where | Only in the computer | On the site |
| What happens | We imagine a leak | We measure gas |

## Why this finds the leak

![The real readings matched against two imagined maps](figures/37-match-the-maps.svg)

- We can only calculate one way: **leak → gas**. A reading of 2.7 doesn't say where the gas came from.
- So we try every place. **We made each map, so we know where its leak is.** Find the map that matches and read its leak off.
- It is a **lookup table of 576 maps**, searched with 20 readings. It only works for one wind; a new wind needs a new table (about 5 s on the Mac GPU).
- **Why 576:** a 24 × 24 grid. The true leak is never more than 1.8% of the site width from a guess, and the target is 5%.
- **How strong is the leak?** Also unknown, so each spot is tried at 16 strengths. A stronger leak gives the same map scaled up, so this needs no extra solver runs.

## Trust: how a guess wins or loses

Every guess starts with equal trust. After reading $k$, the new trust is the old trust times how well the guess fits, rescaled so it all adds up to 1:

```math
\LARGE
p_k(\theta) \;\propto\; p_{k-1}(\theta)\, L_k(\theta)
```

Here $\theta = (𝐱_s, q)$ is one guess: a leak position and a strength. $p_k(\theta)$ is its trust after reading $y_k$, and $L_k(\theta)$ is how well it fits:

```math
\LARGE
L_k(\theta) \;=\; \frac{1}{\sigma_k}\, e^{-z_k^2 / 2}, \qquad z_k \;=\; \frac{y_k - \mu_k}{\sigma_k}
```

- $\mu_k = q m_k(𝐱_s)$ is the gas the guess predicts at that stop: its strength-1 map $m_k$, scaled by $q$.
- $\sigma_k = 0.1 \mu_k + 0.5$ is the normal sensor error.
- $z_k$ is the miss, measured in normal sensor errors.

The answer is the average position, weighted by the final trust $p_n$:

```math
\LARGE
\hat{𝐱}_s \;=\; \sum_{\theta} 𝐱_s\, p_n(\theta)
```

What a miss costs, from the $e^{-z^2/2}$ part:

| Miss, $z$ | Keeps about |
|---|---|
| none | 100% |
| 1× the normal error | 61% |
| 2× | 14% |
| 3× | 1% |

At stop 6 the sensor read 8.9. Spot A said 8.8, a tiny miss, so it kept nearly everything. Spot B said 0.0, about 18 normal errors away, so it was finished. This is **soft** elimination: one noisy reading can't throw out the right spot.

**One reading is not enough.** After stop 1 (2.7), a bigger leak at B fitted too. Stop 6 ruled it out. The real maps are in [notebook 01](../../notebooks/01-leak-finder.ipynb), section 2.

## When several maps fit

Neighbouring spots have almost the same map, so several often fit about equally well. Then the finder gives their average and a 90% range. To narrow it down, measure where the leftover maps **disagree**:

![At the cross, map A expects almost no gas and map B expects a lot](figures/40-where-maps-disagree.svg)

A high reading at the cross backs B; almost nothing backs A. Today the 20 stops are fixed before we start. Choosing the next stop this way is day 9.

## Maths → code

| Maths | Code in `finder.py` | Shape |
|---|---|---|
| gas map for each guess at strength 1, $m$ | `self._unit_maps = run(...)` | `(576, 64, 64)` |
| what each guess says here, $\mu_k = q m_k$ | `unit[:, None] * self.strengths` | `(576, 16)` |
| normal error, $\sigma_k$ | `noise_rel * pred + noise_floor` | `(576, 16)` |
| $\log p_k = \log p_{k-1} - z_k^2 / 2 - \log \sigma_k$ | `update_log_trust` | `(576, 16)` |
| rescale so $\sum p = 1$ | `softmax` in `estimate` | `(576, 16)` |
| answer: average spot, $\hat{𝐱}_s$ | `per_spot @ self.xs` | one number |

- **Logs**, because multiplying many small numbers would round to zero. Multiplying becomes adding.
- **The $\log \sigma_k$ term stays**, because $\sigma_k$ is different for each guess and does not cancel.

## What happened

Seeds 42 to 71, 30 worlds. Found = within 5% of the site width.

| Test | Result |
|---|---|
| 20 even readings | 22 of 30, then 18 of 30 with fresh noise |
| Highest reading wins (simplest rival) | 2 of 30 |
| Readings needed to find 80% | about 36 to 42, from 300 sites (25 readings: 67%; 36: 79%; 42: 83%). The first 30 sites suggested 25 to 30, which was luck |
| 90% ranges with 20 readings | held the truth 54 of 60, then 52 of 60 |
| 90% ranges with 30 or 42 readings | 42 of 60: **too sure of itself** |

[Notebook 01](../../notebooks/01-leak-finder.ipynb) has the first result, [notebook 02](../../notebooks/02-finder-stress-test.ipynb) the stress test.

## Limits

- The same solver makes the pretend site and the maps, so this is optimistic.
- Steady wind, one leak, open ground.
- The mast wind is treated as exact. That is probably part of why the ranges get too narrow, but not all of it.
- If two far-apart places both fit, the average can land between them, where neither is.

## Idea saved for day 7: guess the wind too

Today the finder believes the mast completely. It could treat the mast as "about right" instead (not decided yet):

- Mast says 30°? Also try, say, 25° and 35°, with 576 maps **for each wind**.
- Each guess becomes a pair: "the leak is **here** and the wind is **this**". Pairs that fit gain trust, as now.
- If different winds put the leak in slightly different places and both fit, both stay. So the range gets wider, and more honest.
- **Cost:** 3 winds = 3 × 576 = 1,728 maps, about 15 s instead of 5 (worked out, not timed). Many winds get slow, which is where a neural operator might help.

## What changes later

| Piece | Part it changes |
|---|---|
| PINN, neural operator | How a map gets made |
| Guided readings | Where the sensor goes next |
| Hybrid | Which guesses get tried |

Compare and trust stay the same. The number to beat is **about 36 to 42 even readings**.

## Interview lines (draft)

- "It's grid-based Bayesian source inversion: precompute the forward model for every candidate, then each measurement is a cheap likelihood update."
- "Strength enters linearly, so I marginalise over it for free instead of solving again."
- "Coverage dropped to 70% as I added data. The model error I was ignoring starts to dominate once the noise averages out; wind explained part of it."

## Predictions

| Question | Ayush's guess | What happened | Why |
|---|---|---|---|
| | | | |
