# AETHER evaluation protocol

| | |
|---|---|
| **Scope** | Scenario sets, metrics, comparison rules and reporting for every localisation and forecasting method |
| **Status** | In use since day 2. Set sizes are starting values, to be frozen before any models are compared |
| **Related** | [Experiments](../notebooks/README.md), [architecture](ARCHITECTURE.md), [agent evaluation](LLM_LAYER.md#7-evaluation) |

## 1. Question

> Under unsteady wind observed at a single point, can a learned model localise the source in fewer readings than the classical Bayesian method?

## 2. Protocol

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/protocol-dark.svg">
  <img alt="Evaluation protocol: a seed defines a scenario, simulated sensors pass noisy observations to the method under test, and the score compares its estimate with ground truth that the method never receives" src="assets/protocol-light.svg" width="100%">
</picture>

**Figure 1.** One evaluation. The method under test receives the same observations a deployed system would; only the scorer receives the true source.

## 3. Metrics

Let scenario $r = 1, \dots, N$ have true source position $𝐱_{s,r}$ and estimate $\hat{𝐱}_{s,r}(n)$ after $n$ readings. The site has unit width, so distances are fractions of the site width.

**Localisation error.**

```math
\LARGE
e_r(n) \;=\; \| \hat{𝐱}_{s,r}(n) - 𝐱_{s,r} \|
```

**Localisation rate:** the fraction of scenarios with error within the tolerance $\varepsilon = 0.05$, where $𝟏$ is 1 if the condition holds and 0 otherwise.

```math
\LARGE
R(n) \;=\; \frac{1}{N} \sum_{r=1}^{N} 𝟏 [\, e_r(n) \le \varepsilon \,]
```

**Sample efficiency (primary metric):** the smallest number of readings that localises 80% of held-out scenarios. Lower is better.

```math
\LARGE
n_{80} \;=\; \min \{\, n : R(n) \ge 0.8 \,\}
```

**Coverage:** the fraction of 90% credible intervals $I_{r,d}$ that contain the true coordinate $x_{r,d}$, over both axes $d$. The target is 0.9.

```math
\LARGE
\kappa(n) \;=\; \frac{1}{2N} \sum_{r=1}^{N} \sum_{d=1}^{2} 𝟏 [\, x_{r,d} \in I_{r,d}(n) \,]
```

| Metric | Definition | Reported with |
|---|---|---|
| Sample efficiency | $n_{80}$, above | $R(20)$, and distance travelled from day 10 |
| Coverage | $\kappa(n)$, above | Interval width; wide intervals reach coverage trivially |
| Field error | Root mean square error divided by the size of the true field | |
| Forecast error | Field error at each step ahead | The persistence baseline, "nothing changes" |
| Strength error | Not yet scored; the estimate is reported only | |
| Cost | Training time, inference time, model size | Accuracy, always together |

If a method never reaches 80% within the budget, that is reported. Failed runs stay in the denominator.

**Current baseline.** Uniform grid, classical inference, steady wind, 300 development scenarios: $n_{80}$ is about 36 to 42 and $R(20)$ is 59% ([notebook 02, section 8](../notebooks/02-finder-stress-test.ipynb)).

## 4. Scenario sets

| Set | Size | Purpose |
|---|---|---|
| Train | 2,000 | Fitting models |
| Validation | 200 | Selecting settings |
| Test | 200 | Final comparisons only |
| Hard | 100 | Winds, noise or layouts outside the training range |

- **Split by scenario.** One source, wind, layout and noise seed belongs to one set only, so no two sets share frames from the same scenario.
- **Seeds.** All derive from 42, with no overlap between sets. Seeds 42 to 371 have been used in development and are excluded from the held-out sets.
- **Held-out discipline.** Nothing is tuned on Test or Hard, and every use of Test is logged.
- **Storage.** At 64 × 64 and 50 saved steps, 2,000 scenarios take about 1.6 GB. Data stays out of Git; seeds and generator settings go in.

## 5. Comparison rules

One factor changes at a time.

| Factor | Variants | Held fixed |
|---|---|---|
| **Policy:** where to measure | Random, uniform, uncertainty-guided, learned | Estimator |
| **Estimator:** how to infer | Classical Bayesian, learned, hybrid | Readings |

- All methods receive the same scenarios, noise, reading budget and single wind measurement, so results are compared scenario by scenario.
- The classical method may infer the wind as well as the source. Outperforming a version that assumes steady wind does not count.
- The hybrid has the same number of solver runs as the classical method. Its proposals are reweighted by the classical likelihood, and some candidates still come from the classical grid in case the learned model misses the right region.
- Predictions are written down before each comparison is run.

### Neural operator inside the source search

Only the forward model is exchanged: solver or operator. Accuracy and time are reported together. The solver runs in batches on all cores or the GPU, and reuses results where concentration scales with source strength.

An early timing (21 December, NumPy, eight processes, M4 Pro) solved 1,000 sources on a 64 × 64 grid in about 0.7 s. A speed advantage for the operator is therefore unlikely in the simple case. Finer grids or many candidate winds may favour it; this is untested.

### Travel cost

Each reading costs a fixed amount plus the straight-line distance from the previous one. Every policy is run with and without this cost. No flight is simulated.

## 6. Sensitivity studies

| Factor | Settings | Localised, of 30 | Status |
|---|---|---|---|
| Failed readings | 0%, 10%, 20% | 23, 18, 17 | Done 23 December |
| Assumed noise, relative to true | ½×, 1×, 2× | 19, 18, 17 | Done 23 December |
| Noise scale inferred as an unknown | Same settings | | Not built |

Source: [notebook 02](../notebooks/02-finder-stress-test.ipynb), 20 readings. The 10% failure rate is an assumption; no published rate was found. With 30 scenarios, differences of three or four are within chance.

## 7. Solver verification

Required before any model is trained on solver output.

| Property | Acceptance | Evidence |
|---|---|---|
| Conservation | Total gas constant without a source while no gas reaches an edge | `test_run_keeps_total_over_many_steps` |
| Accuracy | Under 2% against the analytical solution | 0.73% grid-aligned, 0.95% diagonal |
| Convergence | Error falls as the grid is refined | Not yet recorded |
| Positivity | No negative concentration | `test_run_never_makes_negative_gas_in_diagonal_wind` |
| Stability | Diverges only beyond the time-step limit | With diffusion, 80% and 100% stable and 110% diverges; measured on the one-pass scheme ([journal 07](journal/07-time-stepping.md)) |

## 8. Reporting standard

- Three training seeds (42, 43, 44) where time allows; a single-seed result is labelled as such.
- A 95% interval from resampling scenarios, not only a mean.
- Configuration, seed and commit for every reported number, in a notebook listed in the [index](../notebooks/README.md).
- Losses to the classical method, failed runs and known limits.

## 9. Threats to validity

| Threat | Mitigation |
|---|---|
| **Inverse crime.** The same equations generate and solve the data | Generate test data on a finer grid or with altered physics, then reduce to 64 × 64. Not yet done |
| **Ground-truth leakage.** A clean image of the field reveals the source | The gas camera is noisy and partly occluded |
| **Weak baseline.** A poorly tuned classical method flatters a learned one | Tune the classical method and optimise the solver first |
| **Small samples.** Thirty scenarios gave a misleading $n_{80}$ of 25 to 30 | Public results use 300 scenarios in five independent runs |
