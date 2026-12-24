# 04 · The test setup and the leak finder (idea only)

Talked through Monday 21 December 2026. Concept 16 (inverse problems) is still status 0: the Bayesian maths comes on day 2.

**One line:** we have no real data, so we make a pretend site; the leak finder only gets sensor readings and finds the leak by checking many guesses with the same solver.

## The whole setup

![Pretend world, leak finder, grading](figures/21-whole-setup.svg)

1. **We** hide a leak and run the solver once.
2. **The leak finder** gets only the sensor readings. It runs the solver on many guesses and picks the best.
3. **We** grade it: within 5% of the hidden leak?

- **Forward** = leak → gas map. That is all the solver does.
- **Backward** = readings → leak. Done by many forward runs, not a backwards solver.

## What is what

- **Site:** a square, cut into 64 × 64 cells.
- **Gas map:** one number per cell.
- **Sensor reading:** the gas value in the sensor's cell, plus noise. Sometimes missing.
- **Handed to the finder:** the sensor readings (where, when, value, noise level) and the wind at one spot. Nothing else.

## Guesses: pins on the map

![Guessed leak spots on every second cell](figures/24-guess-pins.svg)

- A pin every 2nd cell: $32 \times 32 = 1024$ guesses, 3.1% apart (finer than the 5% target).
- Each pin gets its own layer: a full 64 × 64 map. Stack `(1024, 64, 64)`.
- Strength: run with $q = 1$, then scale (double the leak = double the gas).

## Compare at the sensor cells

![Guesses compared with readings](figures/22-compare-guesses.svg)

The score is the sum of squared misses, so smaller is better. For readings $y_k$ and what a guess predicts, $\mu_k$:

```math
\LARGE
E \;=\; \sum_k ( \mu_k - y_k )^2
```

| Guess | Sum of squared misses | Verdict |
|---|---|---|
| A | $(3.9 - 4.0)^2 + (0.4 - 0.3)^2 = 0.02$ | likely |
| B | $(0.0 - 4.0)^2 + (3.5 - 0.3)^2 = 26.24$ | unlikely |

## One reading leaves a line of good guesses

![Guess scores after one reading](figures/23-guess-scores.svg)

A weak leak close by and a strong leak further upwind can read the same. More readings narrow it down.

---

- **What this is:** brute-force grid search, our classical **baseline**. Every learned model must beat it on the same tests.
- **Other methods:** MCMC and particle filters, common once there are more unknowns (e.g. when the wind must be guessed too). Review to check before citing: Hutchinson, Oh and Chen (2017), from memory.
- **Limit:** the same equations make the pretend data and check the guesses, so results look too good. Proposed fix (not agreed yet): make test data on a finer grid or with slightly different physics.
- **Next:** day 2, turn the error score into probabilities (Bayes) and say how sure we are.
