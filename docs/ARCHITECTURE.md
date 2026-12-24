# AETHER software architecture

| | |
|---|---|
| **Scope** | The system as implemented, with planned components marked |
| **Status** | Living document, revised with each build |
| **Structure** | C4 views (context, component, deployment) with runtime and data views, following the arc42 outline |
| **Related** | [Product requirements](PRODUCT.md), [evaluation protocol](EVALUATION.md), [agent design](LLM_LAYER.md), [decision log](PROGRESS.md#decisions) |

**Notation.** Every diagram carries a key. C4 element types appear in square brackets. Shapes are written `(batch, rows, columns)`.

**Contents.** [1 Drivers](#1-architectural-drivers) · [2 Context](#2-system-context) · [3 Components](#3-component-view) · [4 Numerical core](#4-numerical-core) · [5 Inference](#5-inference-pipeline) · [6 Runtime](#6-runtime-view) · [7 Data](#7-data-model) · [8 Interfaces](#8-interfaces) · [9 Deployment](#9-deployment) · [10 Cross-cutting concerns](#10-cross-cutting-concerns) · [11 Failure modes](#11-failure-modes) · [12 Decisions](#12-design-decisions) · [13 Limitations](#13-limitations-and-technical-debt) · [14 Production](#14-path-to-production)

## 1. Architectural drivers

AETHER infers the position and strength of a gas source from sparse, noisy readings and one wind measurement. Five quality attributes shape the design. Each is tied to a mechanism and to the check that would detect its loss.

| Attribute | Mechanism | Verification |
|---|---|---|
| **Ground-truth isolation** | Inference code receives a `Sensors` object or plain readings, never a `Scenario` | `test_module_cannot_reach_the_truth` in [`test_isolation.py`](../tests/test_isolation.py) |
| **Numerical correctness** | Conservative flux form, limited advection, bounded time step | Analytical solution, conservation and non-negativity tests in [`test_solver.py`](../tests/test_solver.py) |
| **Reproducibility** | All randomness derives from seed 42; each scenario has its own generator | `test_same_seed_gives_same_scenario`, `test_same_scenario_gives_same_readings` |
| **Provenance** | Each estimate is linked to the readings and model that produced it, in the same transaction | `test_links_are_exactly_what_happened`, `test_a_failed_save_leaves_nothing_behind` |
| **Replaceability** | Data sources and methods sit behind narrow interfaces | `test_sim_sensors_follow_the_sensors_shape` |

**Constraints.** Single developer, 82 hours, personal hardware, no paid compute and no network exposure.

## 2. System context

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/context-dark.svg">
  <img alt="System context. An API client sends wind and readings and receives an estimate with its intervals and evidence. A sensing platform supplies gas and mast wind measurements; sending it the next position is planned" src="assets/context-light.svg" width="100%">
</picture>

**Figure 1.** System context. The service accepts readings supplied by a client. In evaluation, readings come from a simulated platform through the `Sensors` interface, which recorded data or a vehicle could implement later.

## 3. Component view

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/components-dark.svg">
  <img alt="Component diagram in three domains: evaluation, which holds ground truth; inference, which sees observations only; and service, which handles requests and records. All numerical work uses solver.py" src="assets/components-light.svg" width="100%">
</picture>

**Figure 2.** Modules in [`src/aether`](../src/aether), grouped by what they may observe. The left-hand line carries the true source from `scenarios.py` to the scorer; it never enters the inference domain.

| Module | Responsibility | Input → output |
|---|---|---|
| [`solver.py`](../src/aether/solver.py) | Advection-diffusion transport; stateless and batched | wind, sources → fields `(B, 64, 64)` |
| [`scenarios.py`](../src/aether/scenarios.py) | Seeded ground-truth worlds | seed → `Scenario`, true field |
| [`sensors.py`](../src/aether/sensors.py) | Observation model: noise, dropout, mast wind error | position → reading or `None` |
| [`finder.py`](../src/aether/finder.py) | Posterior over source position and strength | wind, readings → `Estimate` |
| [`evaluate.py`](../src/aether/evaluate.py), [`sweep.py`](../src/aether/sweep.py) | Scoring and parameter studies | scenarios → error, coverage |
| [`service.py`](../src/aether/service.py) | HTTP interface, validation, map cache | request → saved `Investigation` |
| [`store.py`](../src/aether/store.py) | Persistence and evidence queries | record ↔ SQLite rows |
| [`ontology.py`](../src/aether/ontology.py) | Permitted record types and links, versioned | link → accepted or refused |

**Dependency rule.** `solver.py` depends on nothing else in the package. `finder.py` imports grid and range constants from `scenarios.py`, but no `Scenario` instance; Section 13 records this as debt.

## 4. Numerical core

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/discretisation-dark.svg">
  <img alt="Left: a staggered grid cell with concentration at the centre and fluxes on its faces. Right: one time step as three passes, with the two advection passes swapping order each step" src="assets/discretisation-light.svg" width="100%">
</picture>

**Figure 3.** Left: concentration is stored at cell centres, and wind and flux on cell faces. Right: one time step.

The solver integrates the advection-diffusion equation for concentration $c$, wind $𝐮$, diffusivity $D$ and source $S$:

```math
\LARGE
\frac{\partial c}{\partial t} \;=\; -\,\nabla \cdot ( 𝐮\, c ) \;+\; D\, \nabla^2 c \;+\; S
```

Each pass applies the same conservative update. With face fluxes $F$ in $x$ and $G$ in $y$:

```math
\LARGE
\frac{d c_{j,i}}{d t} \;=\; \frac{F_{i-1/2} - F_{i+1/2}}{\Delta x} \;+\; \frac{G_{j-1/2} - G_{j+1/2}}{\Delta x}
```

The flux leaving one cell enters its neighbour, so mass changes only through the source and the domain edges. The time step is bounded by the fastest wind in each direction and by diffusion:

```math
\LARGE
\Delta t \;\le\; 0.8\, \min \{ \Delta t_x,\; \Delta t_y,\; \Delta t_D \}
```

```math
\LARGE
\Delta t_x = \frac{\Delta x}{\max |u_x|}, \quad \Delta t_y = \frac{\Delta x}{\max |u_y|}, \quad \Delta t_D = \frac{\Delta x^2}{4D}
```

| Property | Choice | Reason |
|---|---|---|
| Grid | 64 × 64, staggered | Face winds need no interpolation; unsteady wind needs no rewrite |
| Advection | van Leer limiter with Courant correction | 13.5% shape error over 40 cells, against 64% for first-order upwind |
| Splitting | One direction per pass, order alternating | Remains non-negative in diagonal wind where the unsplit scheme did not |
| Boundary | Zero-concentration ghost cells | Clean air enters; gas leaving the domain is lost |
| Precision | `float64` on CPU, `float32` on the Mac GPU | The Metal backend has no double precision |

Derivations: [diffusion](journal/05-diffusion-solver.md), [advection](journal/06-wind-solver.md), [time stepping](journal/07-time-stepping.md).

## 5. Inference pipeline

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/inference-dark.svg">
  <img alt="Inference data flow with tensor shapes in three stages: precompute 576 unit maps once per wind, update a 576 by 16 log posterior once per reading, and normalise it into an estimate on request" src="assets/inference-light.svg" width="100%">
</picture>

**Figure 4.** Data flow through `BayesFinder`, with tensor shapes.

The design separates an expensive stage that depends only on the wind from an inexpensive one that depends only on the readings. Concentration is linear in source strength $q$, so one solve per candidate position serves all 16 strengths, and 9,216 hypotheses cost 576 solves.

For reading $y_k$, let $\mu_k = q m_k(𝐱_s)$ be the reading predicted by a hypothesis, where $m_k$ is the unit-strength map sampled at the sensor position. The log posterior is updated additively:

```math
\LARGE
\log p_k \;=\; \log p_{k-1} \;-\; \frac{(y_k - \mu_k)^2}{2 \sigma_k^2} \;-\; \log \sigma_k
```

The $\log \sigma_k$ term is retained because the noise scale $\sigma_k = 0.1 \mu_k + 0.5$ differs between hypotheses and does not cancel.

| Stage | Frequency | Measured cost |
|---|---|---|
| Precompute 576 maps | Once per distinct wind | 4.9 to 5.2 s, Mac GPU |
| Update and estimate, 20 readings | Once per request | 28 to 64 ms for a whole request with cached maps |

Source: [notebook 03](../notebooks/03-baseline-service.ipynb), one machine, one request at a time. Derivation: [Bayesian source finder](journal/10-bayesian-leak-finder.md).

## 6. Runtime view

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sequence-dark.svg">
  <img alt="Sequence diagram for POST /investigations: validate, fetch or build gas maps for the wind, update the posterior per reading, estimate, save in one transaction, respond 201" src="assets/sequence-light.svg" width="100%">
</picture>

**Figure 5.** `POST /investigations`. Grey arrows are returns. The 422 response also covers a request in which every reading failed.

- **Isolation between requests.** `fresh()` shares the read-only maps and allocates a new posterior, so no evidence carries over.
- **Concurrency.** A lock around the cache prevents two requests with the same new wind from both building the maps. While one map set is being built, every other request waits, including those whose wind is already cached.
- **Atomicity.** The investigation, readings, estimate and links commit together or not at all.

## 7. Data model

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/data-model-dark.svg">
  <img alt="Entity-relationship diagram: investigations, readings, estimates and models, joined by part_of, uses and made_by rows in a links table" src="assets/data-model-light.svg" width="100%">
</picture>

**Figure 6.** SQLite schema in crow's foot notation. Every relationship is a row in `links`, not a foreign key: a reading is `part_of` an investigation, and an estimate `uses` readings. A failed reading has no `uses` link, so a reading supports zero or one estimate.

Values are stored in typed tables, and relationships in one generic table. A new relationship is therefore a new permitted value rather than a schema migration. `ontology.py` is the single definition of what is permitted, and each investigation stores the version it was written under.

The cost is that SQLite does not verify that both ends of a link exist. `Store` links only rows inserted in the same transaction, and `test_both_ends_of_every_link_exist` checks the result.

## 8. Interfaces

### Sensing

```python
class Sensors(Protocol):
    def gas(self, x: float, y: float) -> float | None: ...   # None: the reading failed
    def mast_wind(self) -> tuple[float, float]: ...          # speed, direction in radians
```

### Inference

```python
class BayesFinder:
    def __init__(self, wind: tuple[float, float], ...) -> None: ...      # solves the maps
    def fresh(self) -> BayesFinder: ...                                  # same maps, uniform prior
    def update(self, x: float, y: float, reading: float | None) -> None: ...
    def estimate(self) -> Estimate: ...
```

### HTTP

| Method and path | Success | Errors |
|---|---|---|
| `POST /investigations` | `201`, the saved investigation | `422` invalid input, or every reading failed |
| `GET /investigations/{id}` | `200`, the saved investigation | `404` unknown |
| `GET /investigations/{id}/evidence` | `200`, the readings and model behind the estimate | `404` unknown |

| Field | Constraint |
|---|---|
| `wind.speed` | 0.2 to 0.8 |
| `wind.direction` | radians, the direction the wind blows toward: 0 is right, π/2 is down |
| `readings` | 1 to 1,000 items |
| `readings[].x`, `y` | 0 to 1; `y` increases downward |
| `readings[].gas` | number, or `null` for a failed reading |

Unknown fields, NaN and infinity are refused. The full OpenAPI schema is served at `/docs`.

### Planned

`Forecaster` (field and wind → future fields) and `Policy` (estimate, position and remaining budget → next position) are specified in the [plan](PLAN.md#interfaces-that-stay-fixed).

## 9. Deployment

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/deployment-dark.svg">
  <img alt="Deployment: one local process serves HTTP on 127.0.0.1:8000, solves maps on the Mac GPU, keeps eight winds in memory and writes a single SQLite file" src="assets/deployment-light.svg" width="100%">
</picture>

**Figure 7.** Current deployment: one process on one machine, reachable only from that machine.

```bash
python -m aether.service    # http://127.0.0.1:8000/docs
```

## 10. Cross-cutting concerns

| Concern | Approach |
|---|---|
| **Validation** | Pydantic models at the HTTP boundary; range checks in `SimSensors`; link checks in `Store` |
| **Determinism** | The scenario and its sensors draw from separate seeded streams. Parameter sweeps draw failures from a third, so failure rates are compared on identical readings |
| **Uncertainty reporting** | Position carries a standard deviation and a 90% credible interval per axis. Strength is reported without an interval |
| **Calibration warning** | The service attaches a warning from 25 readings, where the intervals are known to be too narrow |
| **Security** | Loopback only, no authentication. Exposure beyond the host would need authentication, rate limits and a review |
| **Testing** | Tests are written first where the answer is known: hand-computed cases, conserved quantities, an analytical solution |
| **Consistency** | Code style, diagrams, document structure, names and headline results are checked by `test_brand.py`, `test_docs.py` and `test_consistency.py` |
| **Observability** | Uvicorn access logs only. Metrics and tracing are not implemented |

## 11. Failure modes

| Failure | Effect | Current handling |
|---|---|---|
| A reading fails | Less evidence | Stored as `null`, excluded from the update and from `uses` links |
| Every reading fails | No evidence | `422` |
| Wind measurement is wrong | Biased maps and overconfident intervals | None. The mast wind is treated as exact |
| Wind changes during a survey | Maps no longer describe the site | Not detected |
| No single source fits the readings | An estimate is still returned | Not detected; a goodness-of-fit check is needed |
| Posterior has two separate modes | The mean may lie between them | Visible only as a large spread |
| Process stops during a save | None | The transaction rolls back |
| Database has the previous layout | Service refuses to start | The error names the upgrade script |

## 12. Design decisions

The [decision log](PROGRESS.md#decisions) holds every decision with its date and evidence. These determine the architecture.

| Decision | Alternative | Rationale | Consequence |
|---|---|---|---|
| Finite volume in flux form | Finite differences on the equation directly | Mass is conserved by construction | Winds must be supplied on cell faces |
| Grid-based Bayesian inference | MCMC, particle filter, a learned model | Exact on the grid, deterministic, and a sound baseline | Cost grows quickly with each added unknown, such as wind |
| Precompute per wind, then look up | Solve per request | A repeated wind costs milliseconds, not seconds | Reused only when the wind matches exactly |
| `Sensors` as a structural protocol | A base class, or direct simulator calls | A new data source needs no inheritance and no change to inference | The observation model must be stated separately |
| SQLite with one links table | PostgreSQL; a graph database | One user, short link chains, no server to operate | One writer at a time; link integrity is enforced in code |
| Language model outside the numerical path | Language model as controller | Results stay reproducible and testable without it | Every quantity it reports must come from a tool |

## 13. Limitations and technical debt

| Item | Consequence | Resolution |
|---|---|---|
| Coverage of the 90% intervals falls to 63% at 49 readings | Intervals cannot be taken at face value | Infer the wind jointly with the source; proposed for day 7 |
| The same solver generates and inverts the data | Results are optimistic (an "inverse crime") | Generate test data on a finer grid or with altered physics |
| The prior matches the range scenarios are drawn from | Sources outside 0.2 to 0.8 cannot be represented | Test on the planned out-of-range set |
| `finder.py` imports constants from `scenarios.py` | Inference depends on an evaluation module | Move shared constants to a configuration module |
| Strength estimates are not scored | Their accuracy is unknown; only position is evaluated | Add strength error to `score` |
| One estimate per investigation | Sequential measurement needs one per reading | Extend the evidence query with measurement planning |

## 14. Path to production

None of this is implemented. The table records what would replace each part at operational scale, and why.

| Component | Prototype | Production equivalent | Driver |
|---|---|---|---|
| Forward model | 2D solver, one GPU | Batched GPU simulation service, 3D dispersion model | Site geometry, resolution |
| Map construction | In the request, under a lock | Background job on wind arrival; cache with expiry | Latency, changing wind |
| Sensing | `SimSensors` | Device drivers or replayed logs behind `Sensors` | Field data |
| Inference | In-process | Stateful worker consuming a stream of readings | Several concurrent investigations |
| Records | SQLite file | PostgreSQL with tested migrations | Concurrent writers |
| Evaluation | Run by hand | Regression suite that gates each release | Model changes |
| API | Loopback, no authentication | Authenticated gateway, queue, metrics and traces | Multiple users |
