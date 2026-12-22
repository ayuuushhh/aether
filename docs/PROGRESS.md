# Progress

## Now

- **Implementation gate: OPEN.** `docs/PLAN.md` agreed 21 December 2026.
- **Phase:** lesson 1 done and solver design agreed; B1 code not started; day 1 of 14 (21 December 2026 to 3 January 2027)
- **Hours used:** 0 of 82 counted (day 1 lesson hours not yet confirmed)
- **Next step:** day 2: build the solver (mixing flow first, then upwind wind, then the limited correction), check it against an exact answer, then the Bayesian leak finder. Journal pages 01–04 in `docs/journal/` hold the lesson diagrams.

## Hours by build

| Build | Planned | Used |
|---|---|---|
| B1 Physics | 12 | 0 |
| B2 Shared encoder | 4 | 0 |
| B3 Fusion | 6 | 0 |
| B4 Field generator | 6 | 0 |
| B5 Forecaster | 9 | 0 |
| B6 Sensing policy | 11 | 0 |
| B7 Shrink and serve | 5 | 0 |
| B8 LLM layer | 18 | 0 |
| Write-up | 7 | 0 |
| Buffer | 4 | 0 |

## Decisions

**Confirmed**

| Date | Decision |
|---|---|
| 2026-12-21 | AETHER is the product; first application is simulated gas leak investigation |
| 2026-12-21 | The LLM is an operator layer, never the physical controller |
| 2026-12-21 | Start date is today, 21 December 2026 |
| 2026-12-21 | The 14-day plan: 8 builds, 44 science / 23 applied AI and systems / 12 write-up and buffer |
| 2026-12-21 | LLM layer raised from 11 h to 18 h and started on day 3. The 7 h come from B1, B2, B3, B4 and B5, which get shallower; all 29 concepts stay |
| 2026-12-21 | Scenario: steady single leak first, then changing wind, then obstacles |
| 2026-12-21 | Main question: readings needed to get within 5% of the site width, against random and evenly spread readings |
| 2026-12-21 | Camera input: a noisy, partly blocked gas camera |
| 2026-12-21 | We code together. Claude helps a lot and Ayush stays close to the important lines. This replaces the charter's "Ayush writes core algorithms" (section 8) (replaced 2026-12-22) |
| 2026-12-21 | Storage, for now: one SQLite file for records, links, document text and tool logs. Gas fields, weights, training data and hidden truth stay as separate files. Revisit if several users or processes need to write at once |
| 2026-12-21 | Two upgrades, 79 h to 82 h: the neural operator is tested inside the leak search (2 h), and policies pay for travel distance (1 h). Totals above are now 47 science / 23 applied AI and systems / 12 write-up and buffer |
| 2026-12-21 | Headline question: when the wind keeps changing and we only measure it at one point, can a learned model find the leak in fewer readings than the classical method? Replaces the earlier main question; the 5% target stays. The classical method must be allowed to guess the wind too |
| 2026-12-21 | Positioning: a solid prototype with strong scope for physical AI and drones. Claims stay limited to what we have tested |
| 2026-12-21 | `Platform` interface: every reading goes through "go to this spot and measure". Simulated now, replaceable by recorded data or a drone later. Built on day 2 |
| 2026-12-21 | Third contender: a hybrid leak finder on day 11, where the learned model suggests and the classical method checks. Costs 1 h of buffer. Split is now 48 science / 23 applied AI and systems / 11 write-up and buffer; total stays 82 h |
| 2026-12-21 | Planning is done. The point is to learn, so no more feasibility debates; the experiments will answer those questions as we go |
| 2026-12-21 | The GitHub repo (`aether`) stays public during development. Replaces the charter's "keep private" default, so keep personal details out of the docs and journal |
| 2026-12-21 | Solver moves gas across cell borders: what leaves one cell arrives in the next. Wind uses the limited (van Leer) border guess; we build plain upwind first, then add the correction. Why: a throwaway test with diagonal wind read 23.5% low with upwind, 0.2% low with central, 1.9% low with limited, and central can go negative in strong wind |
| 2026-12-21 | Solver picks its own time step: 80% of the safe limit, worked out from the strongest wind. A rule of thumb for now; on day 2 compare 80% with 100% |
| 2026-12-21 | The leak is shared between its 4 nearest cell centres, by how close it is in each direction. Why: readings then change smoothly as the leak moves, which the leak finder needs for gradients on day 3 |
| 2026-12-21 | Solver written in PyTorch and run on many leaks at once: `c` has shape `(B, 64, 64)`. Why: the leak finder tests many guesses, and day 3 needs gradients without a rewrite. Use double precision for the exact-answer checks |
| 2026-12-22 | Project environment: conda env `aether` from `environment.yml`, Python 3.12, package installed in editable mode from `pyproject.toml`. Checked: torch 2.16.0 imports and the Mac GPU (MPS) is available |
| 2026-12-22 | Claude writes the code. Ayush focuses on concepts, how the maths becomes code, architecture, and "the ropes": how real systems are built around the code (platform, services, data, infra, AI engineering), and must be able to explain any core line. Guardrail: Ayush writes the key lines from scratch once each for the upwind flux, the Bayes update, a training step and the agent loop, as interview practice. Replaces the 2026-12-21 "we code together" row. Lessons run through the `aether-teach` skill |
| 2026-12-22 | Test first where the right answer is known: core algorithms and interfaces (`Platform`, API, tools). Models and services are tested after; every bug fix gets a test; plots, notebooks and quick experiments get none. Why: the test is the prediction written as code and costs little; a guessed cost of 3 to 4 h over the project (not measured) |
| 2026-12-22 | C++ is a possible later extension, not MVP: (1) faster solver or numerics via pybind11, (2) inference runtimes, sensor pipelines and edge deployment. Recorded under "After the two weeks" in `docs/PLAN.md`. Revisit only once the core works, if profiling, performance needs or learning value justify it. No C++ in the current architecture |
| 2026-12-22 | One base seed for the whole repo: 42, set through `aether.seed` (`SEED`, `set_seed()`). Anything needing many seeds (scenarios, repeat training runs) derives them from 42, e.g. 42, 43, 44, so sets never repeat each other. Design choice by Ayush |
| 2026-12-22 | Words: a **border** is the line between two cells (gas never lost there); an **edge** is the end of the grid (gas crossing it is lost to clean air). Fixed meanings live in `docs/GLOSSARY.md`. Asked for by Ayush |
| 2026-12-22 | Comment only what is unconventional or not obvious (physics choices, sign conventions, tricks, magic numbers, tensor shapes). Plain code reads on its own; teaching explanations go in the journal. Asked for by Ayush |
| 2026-12-22 | Wind is stored on the borders and edges (staggered grid): `ux` has shape `(B, H, W+1)`, `uy` `(B, H+1, W)`, or a single number. Why: the flux needs wind at the border, so no averaging step; steady wind still works by broadcasting; varying wind later needs no rewrite. Wind measured at cell centres gets averaged onto borders once, outside the solver. Chosen by Ayush |
| 2026-12-22 | No check questions, quizzes or required predictions during lessons: Claude explains, Ayush asks. Guesses Ayush offers still go in the prediction table. Replaces the "Predict" step of the teaching loop. Asked for by Ayush |
| 2026-12-22 | Limited wind correction uses the one-step form: correction × (1 − C), C = \|u\| Δt / Δx, so `wind_rate` takes `dt` and forward Euler stays. Why: 1D check, smooth bump carried 40 cells: upwind 64% shape error, limited without (1 − C) squared the bump into a block, two-stage step 21%, (1 − C) 13.5%. Chosen by Ayush |
| 2026-12-22 | One time step = wind left–right, then wind up–down, then mixing (dimensional splitting), each forward Euler. Step = 80% of the tightest of Δx/max\|ux\|, Δx/max\|uy\|, Δx²/(4D). Why: moving both wind directions at once went negative with diagonal wind and no mixing even at 80% (needed 50%); two passes stayed non-negative at 100% with a sharper peak (0.998 vs 0.945). Chosen by Ayush |
| 2026-12-22 | The two wind passes swap order every step, so neither direction always goes first. Why: with wind that varies across the site the order moved 0.56% of the gas; swapping cut the lopsidedness on a mirror-symmetric test from 0.817% to 0.020%. Asked for by Ayush |

**Proposed by Claude, not agreed**

| Topic | Proposal | Why |
|---|---|---|
| Final product | `docs/PRODUCT.md`: the 8-step demo, what is in the app, and the "done" checklist | Tells us what we are building towards |
| Web page | Not scheduled yet. First simple page on day 3, chat box on day 8, tidy up on day 13; Claude writes it | The plan lists a dashboard but gives it no slot |
| LLM layer design | `docs/LLM_LAYER.md`, first draft, including a versioned ontology that grows as we build | Settled piece by piece on days 3, 8, 11 and 12 |
| Headline number | Readings needed for 80% of held-out scenarios to be within 5% | One clear number that still counts failed runs |
| Test data | Made on a finer grid or with slightly different physics | Avoids results that look too good |

**Decide later:** which local LLM, after a quick speed and quality check before the agent work on day 8.

**Settled by the agreed plan:** simple dashboard only, no simulated flight, and 90% intervals should contain the truth about 90% of the time.

## Evidence so far

**2026-12-21, throwaway feasibility check (assistant-written, not in the repo).** Steady 2D plume, one source, Bayesian grid search. Share of runs that placed the source within 5% of the site width after 20 readings:

| Reading strategy | Wind known | Wind 20° wrong |
|---|---|---|
| Uncertainty-guided | 96% | 92% |
| Evenly spread | 46% | 10% |
| Random | 33% | 9% |

200 runs per cell, one wind direction, one noise level. **Limit:** the same equations made the data and solved it, so this is optimistic. It suggests learned models need a harder scenario to be useful; it does not show that they help there.

**2026-12-21, throwaway timing (assistant-written, not in the repo).** A batched NumPy solver on 8 processes ran 1,000 possible leaks on a 64 × 64 grid, 825 time steps each, in about 0.7 s. One wind, open ground. **Meaning:** "the learned model is faster" is not a safe headline for the simple case.

**2026-12-21, throwaway headroom check (assistant-written, not in the repo).** Wind varies in space and time, measured at one mast; 20 evenly spread readings, the same for every method. Share of runs within 5% of the site width:

| Method | Mild variation (20% of mean wind) | Strong variation (40%) |
|---|---|---|
| Knows all the wind (unreachable best case) | 55% | 56% |
| Classical, 50 wind guesses | 32% | 20% |
| Classical, assumes the mast wind everywhere | 31% | 19% |

100 runs each, about ±10 points. On 36 separate cases, going from 50 to 150 guesses moved the result from 22% to 25%, which is within noise. **Meaning:** messy wind leaves room for improvement over a simple classical method. **Limits:** a smarter classical method could close some of the gap, some of it cannot be closed by anyone, no learned model was tested, and the same equations made and solved the data.

## Session log

| Date | Hours | Done | Next |
|---|---|---|---|
| 2026-12-21 | not counted | Reviewed the spec, ran the feasibility check, created `CLAUDE.md`, the coverage matrix and this log; agreed `docs/PLAN.md`; raised the LLM layer to 18 h; drafted `docs/LLM_LAYER.md` and `docs/EVALUATION.md` | Lesson 1, then the solver |
| 2026-12-21 | not yet confirmed | Lesson 1: advection–diffusion, forward Euler, blow-up limit; agreed the five solver design choices; talked through the test setup and grid-search leak finder; journal pages 01–04 with diagrams | Day 2: code the solver |

## Journal

Our shared student notes, newest day first. Short, plain English, one entry per day. Claude drafts the first three parts; "Ayush's notes" is his own words, and Claude never fills it in or edits it. Full pages on single concepts go in `docs/journal/`.

### Day 1, Monday 21 December 2026: planning and lesson 1

**What we did**
- Reviewed the AETHER charter and agreed a 14-day, 79-hour plan.
- Set up how we work: we code together in small steps.
- Gave the LLM side more time (11 h to 18 h) and chose SQLite for storage.
- Lesson 1: took the gas equation apart symbol by symbol, then forward Euler and when it blows up.
- Agreed the solver design: count gas crossing cell borders, limited wind method, 80% time step, leak shared over 4 cells, PyTorch with many leaks at once.

**How it happened**
- A quick test showed the simplest gas leak is already easy for a classical method, so we added changing wind and obstacles to give learned models a fair challenge.
- The first plan squeezed the LLM topics. Ayush spotted it, and we moved 7 hours from the science builds.
- Ayush asked if the ontology could evolve. The draft had missed that, so it now has versions.
- We wrote down what the finished product is, because the plan had tasks but no clear end point.
- Claude pitched a big speed-up from a learned model using made-up timings. A real timing showed the plain solver is already fast, so the headline idea changed.
- In the lesson, Claude's words got in the way: "wall" for a cell border, and "sensor reading" before saying it is just one cell's value plus noise. Ayush asked for simpler words; that became the "Keep it short" rule.
- A throwaway test surprised us: the simplest wind method read 23.5% too low when the wind blew diagonally, so we picked the limited method.
- One drawing put a sensor in the wrong place; Claude corrected it.

**Key learning points**
- **Where you measure matters a lot.** After 20 readings, choosing each spot by uncertainty found the leak in 96% of runs; random spots managed 33%.
- **Be suspicious of great results.** Our test used the same equations to make the data and to solve it, which makes it look better than it would in real life.
- **Time the simple method before promising a speed-up.** We guessed 33 minutes; the real answer was 0.7 seconds.
- **Measure the gap before trying to fill it.** With messy wind, a simple classical method found about 20% of leaks, against 56% if it knew all the wind. That gap is the room we have to play in.
- **The LLM is a translator, not the scientist.** It turns a request into a tool call and a result into an answer. The physics code does the rest.
- **Three LLM pieces, three jobs.** The ontology says what exists and how it links, RAG finds the right text, and the agent decides what to look up.
- **SQLite is one file that remembers everything.** Big arrays stay outside it as normal files.
- **The gas equation is bookkeeping for one cell:** change = wind brings + mixing evens out + leak adds. Our cell: `+3 + 0.4 + 0 = 3.4`.
- **`∇c` is an arrow to more gas; `∇²c` compares a cell with its neighbours.**
- **Forward Euler: new = old + Δt × rate now.** It is integration with rectangles.
- **Blow-up rule: a cell can't give away more gas than it has in one step.** For our grid, `Δt` about 0.01; tested: 0.010 settles, 0.011 blows up.
- **Forward = leak → gas map. Backward = readings → leak,** done by running forward on many guesses and keeping the best fit.

**Still fuzzy / to come back to**
- How the forward solver, the pretend world and the leak finder fit together took a long time to click. Re-read `docs/journal/04-leak-finder-setup.md`.
- Unanswered prediction: double the wind, same leak. Does a downwind sensor read higher, lower or the same?
- How the error score becomes "how sure we are" (Bayes, day 2).

**Ayush's notes**
- 
