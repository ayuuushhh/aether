# AETHER product requirements

| | |
|---|---|
| **Scope** | Intended use, requirements and acceptance criteria for the two-week prototype |
| **Status** | Draft. Positioning and the headline question were agreed on 21 December 2026; the demonstration and acceptance criteria await agreement |
| **Related** | [Architecture](ARCHITECTURE.md), [evaluation protocol](EVALUATION.md), [plan](PLAN.md) |

## 1. Problem

Locating a gas leak means inferring an unseen source from a small number of point measurements. Each measurement costs time and travel, is noisy, and depends on a wind that is itself only partly observed. Three questions follow:

1. Where is the source, and how strong is it?
2. How certain is that estimate?
3. Where should the next measurement be taken?

AETHER addresses the first two today. The third is planned.

## 2. Positioning

AETHER is a prototype of the decision-making layer for physical AI: it estimates the state of a physical space, quantifies the uncertainty and selects where a sensor or vehicle should measure next. Simulated gas leaks are its first application.

**Intended user.** A safety engineer investigating a site. In this phase that user is a design assumption; no user research has been carried out.

**Claims policy.** Supported: "a working prototype, tested in simulation, designed so that a vehicle could take the readings". Not supported: "finds real gas leaks", "drone-ready" or "novel".

## 3. Research question

> Under unsteady wind observed at a single point, can a learned model localise the source in fewer readings than the classical Bayesian method?

The success metric is **sample efficiency**: the number of readings needed to localise 80% of held-out sources within 5% of the site width. The figure to improve on is about 36 to 42 readings on a uniform grid ([notebook 02](../notebooks/02-finder-stress-test.ipynb), steady wind). A negative result, with reasons, is a valid outcome.

A secondary question concerns the accuracy and speed of the source search when a neural operator replaces the solver.

## 4. Concept of operations

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/lifecycle-dark.svg">
  <img alt="Investigation lifecycle: request, measure, infer, then report if certain or out of budget, otherwise plan the next position and measure again. The stopping rule and planning are not built" src="assets/lifecycle-light.svg" width="100%">
</picture>

**Figure 1.** Lifecycle of one investigation. Solid elements exist today and operate on a fixed set of readings; dashed elements close the loop.

### Demonstration scenario

Planned for day 14, about five minutes, on a scenario the system has not seen.

| Step | User | System | Demonstrates |
|---|---|---|---|
| 1 | Opens a site | Shows the map and wind; the source is hidden | Unseen scenario |
| 2 | "Find the leak in Zone B with 20 readings" | Converts it to a typed request and asks for confirmation | Agent, ontology, guardrails |
| 3 | Observes | Takes readings in sequence, limiting travel; updates field, source and uncertainty | Inference, adaptive measurement |
| 4 | Waits | Stops when certain or out of budget, and states which | Uncertainty |
| 5 | "Where will the gas be next?" | Shows a forecast | Forecasting |
| 6 | "Why did you measure there?" | Answers from saved records, with sources | Evidence, retrieval |
| 7 | "Compare with random readings" | Shows this run and the results over the full test set | Evaluation |
| 8 | Reveals the truth | Shows the true source in a labelled evaluation view | Accuracy |

## 5. Requirements

**Status:** *Met* has a passing test or a recorded result; *Partial* names what is missing; *Planned* is not started.

### Functional

| ID | Requirement | Verification | Status |
|---|---|---|---|
| F1 | Estimate source position and strength from readings and one wind measurement | 300-site evaluation, notebook 02 | Partial: position evaluated, strength reported but not scored |
| F2 | Report a 90% credible interval on each position coordinate | Coverage, notebook 02 | Partial: reported, but overconfident |
| F3 | Accept failed readings | `test_failed_reading_changes_nothing` | Met |
| F4 | Record every estimate with the readings and model behind it | `test_evidence_is_the_readings_that_worked` | Met |
| F5 | Select the next measurement position, accounting for travel | Readings and distance, by strategy | Planned |
| F6 | Stop when certain or out of budget, and state which | Closed-loop test | Planned |
| F7 | Forecast the gas field | Error against horizon, compared with persistence | Planned |
| F8 | Accept natural-language requests and answer with evidence | Agent evaluation set | Planned |
| F9 | Resume an interrupted investigation | Restart test | Partial: saved records survive a restart |

### Non-functional

| ID | Requirement | Verification | Status |
|---|---|---|---|
| N1 | Ground truth never reaches a method or agent | `test_module_cannot_reach_the_truth`; labelled evaluation view | Partial: inference and service tested, no agent or view yet |
| N2 | The 90% intervals contain the truth about 90% of the time, or the shortfall is reported | Coverage, notebook 02 | Partial: shortfall reported, 63% to 83% |
| N3 | The system gives identical scientific results without the language model | Swap test | Planned |
| N4 | Every quoted number is reproducible from a notebook or test | Repository hook, review | Partial: some early checks were not kept |
| N5 | A fresh clone runs the full demonstration from documented steps | Clean-machine trial | Planned |
| N6 | The solver matches known solutions | `test_run_matches_exact_blob_wind_right` and `_diagonal` | Met |
| N7 | Code, documents, diagrams and quoted results agree and follow one standard | `test_consistency.py`, `test_brand.py`, `test_docs.py`; review for the rest | Partial: wording and secondary numbers rely on review |

## 6. Scope

A model enters the product only if it improves on the current version under the same tests. Until then the classical method serves that function, so the product always works.

| In the product | In the experiment report |
|---|---|
| Simulator and sensors | Physics-informed neural network |
| Source and field estimate with uncertainty | Diffusion and flow matching |
| Adaptive measurement with travel cost | Contrastive and self-supervised pretraining |
| Forecaster | Miniature vision-language and vision-language-action models |
| Agent, tools, ontology, retrieval | Imitation and reinforcement learning |
| Records, API, web page | Distillation, quantisation, distributed training |

**Out of scope.** Real gas or field data, vehicle flight, safety certification, multiple simultaneous sources, three dimensions, multiple users and hosted deployment.

**Minimum viable result.** If time runs short: steady and unsteady wind without obstacles, the classical estimate, adaptive measurement, a simple forecast, one web page, and the agent with its tools and retrieval. Learned models then appear in the report only.

## 7. Acceptance criteria

**Function**
- [ ] A fresh clone starts from documented steps and runs the demonstration on an unseen scenario (N5).
- [ ] The same investigation runs without the language model, with identical scientific results (N3).
- [ ] A stopped investigation resumes after a restart (F9).

**Scientific validity**
- [ ] The solver passes its checks against known answers (N6).
- [ ] Sample efficiency is reported for every strategy over the full test set, whichever performs best.
- [ ] Coverage of the 90% intervals is about 90%, or the shortfall is reported (N2).
- [ ] Ground truth appears only in the labelled evaluation view (N1).

**Consistency**
- [ ] Code, documents, diagrams and quoted results agree, and every consistency test passes (N7).

**Agent**
- [ ] Scores are recorded for the full evaluation set in the [agent design](LLM_LAYER.md).
- [ ] Every number in an answer traces to a saved record.
- [ ] The agent declines to answer when the evidence is missing.

**Understanding**
- [ ] All 37 topics have an accurate status, and each finished concept has a journal page.
- [ ] Ayush can present the demonstration and explain each part without notes.

## 8. Development path

| Stage | Source of readings | What it would establish |
|---|---|---|
| **Current** | Simulated sensors | The method works under controlled evaluation |
| Next | Recorded gas-release data | Robustness to real measurements |
| Later | Vehicle simulator with flight and battery limits | Selected positions are reachable |
| Long term | Vehicle in supervised trials | Operation outside simulation |

The estimate, uncertainty and next-measurement loop could extend to radiation, heat or water contamination. Each would need its own forward model and evaluation.
