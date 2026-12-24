# How we evaluate the science

Set up on day 2 and used by every model after that. LLM evals are in `LLM_LAYER.md`. Counts are starting values; adjust them once we know how long runs take, then freeze them before comparing models.

## Question

When the wind keeps changing and we only measure it at one point, can a learned model find the leak in fewer readings than the classical method?

Every method must be treated fairly:
- All see the same readings and the same single wind measurement.
- The classical method is allowed to guess the wind as well as the leak. Beating a version that assumes steady wind does not count.
- The hybrid gets the same number of solver runs as the classical method. Its suggestions are reweighted by the classical maths, so a bad suggestion cannot pass unchecked. Some suggestions still come from the plain classical guesses, in case the learned model misses the right area.
- Write down our prediction before running the comparison.
- Choose the reading spots the same way for all of them first, so we compare the estimates and not the routes.

**Headline number, sample efficiency:** the readings needed for 80% of held-out scenarios to be within 5%. Fewer is better. Agreed 24 December 2026.
Show beside it: the share found with the same 20 readings, and the distance flown (from day 10).
Also plot the share of scenarios within 5% after each reading. If a strategy never reaches 80% inside the budget, report that; do not drop the failed runs.

## Scenario sets

| Set | Starting size | Used for |
|---|---|---|
| Train | 2,000 | Fitting models |
| Validation | 200 | Choosing settings |
| Test | 200 | Final comparisons only |
| Hard | 100 | Winds, noise or layouts outside the training range |

- A scenario is one leak, wind, layout and noise seed. It belongs to one set only, so frames from one scenario never appear in two sets.
- At 64 × 64 and 50 saved time steps, 2,000 scenarios take about 1.6 GB. They stay out of Git; the seeds and generator settings go in. Scenario seeds are derived from the base seed 42, with no overlap between sets.
- Do not tune on Test or Hard. Log every time Test is used.

## Sensitivity checks

- **Failed readings:** run the classical finder with 0%, 10% (default) and 20% of readings missing. The 10% is an assumption (no published rate found, 22 Dec); if the result moves a lot, report it. **Done 23 Dec** ([notebook 02](../notebooks/02-finder-stress-test.ipynb)): 23, 18 and 17 of 30 found.
- **Wrong noise belief:** real sensor noise stays at 10% + 0.5; the finder believes ½× or 2× that. Run once with the noise fixed at the belief, once with the noise size as an unknown, to see whether learning it helps. **First half done 23 Dec** (same notebook): 19, 18 and 17 of 30 found at ½×, 1× and 2×; learning the noise size is not built yet.

## Fair comparisons

Two things vary, so change one at a time:

- **Where to measure (policy):** random, evenly spread, uncertainty-guided, then learned policies. Keep the estimator fixed.
- **How to estimate (estimator):** classical Bayes, learned models, then the hybrid. Keep the readings fixed.

Everyone gets the same scenarios, noise, reading budget and information about the wind. Because scenarios are shared, compare methods scenario by scenario.

## Learned model inside the leak search

Swap only the "predict the gas" step: physics solver or neural operator. Report accuracy and time together.

The solver must be a fair rival:
- It runs many leaks at once, on all cores or the GPU.
- For a known wind, gas scales with the leak and adds up, so results can be reused instead of solved again.

First timing (21 December, NumPy, 8 processes, M4 Pro): 1,000 leaks on a 64 × 64 grid took about 0.7 s. So the operator is unlikely to win on speed in the simple case. It may have a chance on finer grids or when many winds must be tried; that is a guess to test.

## Travel cost

Each reading costs a fixed amount plus the distance from the last one. Report readings and total distance. Run every policy with and without the cost. Movement is a straight line; no flight is simulated.

## Metrics

| Metric | Meaning |
|---|---|
| Source error | Distance from the estimate to the true leak, divided by site width |
| Field error | Root mean square error divided by the size of the true field |
| Forecast error | Field error at each step ahead, against "nothing changes" |
| Coverage | How often a 90% interval contains the truth; the goal is about 90% |
| Interval width | Good coverage from huge intervals is not useful, so report both |
| Cost | Training time, inference time and model size |

## Reporting

- Trained models: 3 seeds (42, 43, 44) where time allows; say so when it is only 1 (42).
- Give a 95% range from resampling scenarios, not just an average.
- Record the config, seed and commit for every reported number, in a notebook listed in `notebooks/README.md`.
- Report losses to the classical method, failed runs and known limits.

## Traps to avoid

- **Same equations on both sides.** If the simulator that made the data also solves the problem, results look too good. Generate test data on a finer grid or with slightly different physics, then shrink it to 64 × 64.
- **Hidden truth leaking in.** A clean picture of the gas field gives away the answer. The camera is noisy and partly blocked.
- **Weak rivals.** Tune the classical method properly too, and make the solver fast before claiming a speed-up.

## Solver checks (before any model is trained)

- With no leak and closed edges, total gas stays constant.
- Matches a known exact solution, and the error shrinks as the grid gets finer.
- No negative gas; blows up only when the time step breaks the stability limit.
