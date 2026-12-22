# Progress

## Now

- **Implementation gate: OPEN.** `docs/PLAN.md` agreed 21 December 2026.
- **Phase:** day 2 of 14 (21 December 2026 to 3 January 2027). Solver, leak, scenarios and simulated sensors done (37 tests; exact blob within 1%). Bayesian leak finder and scoring not started.
- **Hours used:** about 8 of 82 (one sitting, 21 Dec 18:00 to 22 Dec 04:15 less a 2 h break; split between lesson 1 and day 2 not confirmed)
- **In lesson:** Bayesian leak finder, phase 4. Taught: guesses, Bayes update with worked numbers, estimator vs policy (evenly spread first), maths → code map. Four design calls proposed, not yet agreed (see Proposed). **Next step:** agree them, then Ayush writes the Bayes update line (`log_trust += ...`) as his interview rep, then build `BayesFinder` and `score`, run on a few scenarios. Then day 3.
- **B1 at risk:** about 8 of 12 h used with the leak, `Sensors`, scenarios, leak finder, baseline service, gradients and the PINN still to come. See the session log.

## Hours by build

| Build | Planned | Used |
|---|---|---|
| B1 Physics | 12 | ~8 (split across days 1–2 not confirmed) |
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
| 2026-12-21 | `Platform` interface (renamed `Sensors` on 22 Dec): every reading goes through "go to this spot and measure". Simulated now, replaceable by recorded data or a drone later. Built on day 2 |
| 2026-12-21 | Third contender: a hybrid leak finder on day 11, where the learned model suggests and the classical method checks. Costs 1 h of buffer. Split is now 48 science / 23 applied AI and systems / 11 write-up and buffer; total stays 82 h |
| 2026-12-21 | Planning is done. The point is to learn, so no more feasibility debates; the experiments will answer those questions as we go |
| 2026-12-21 | The GitHub repo (`aether`) stays public during development. Replaces the charter's "keep private" default, so keep personal details out of the docs and journal |
| 2026-12-21 | Solver moves gas across cell borders: what leaves one cell arrives in the next. Wind uses the limited (van Leer) border guess; we build plain upwind first, then add the correction. Why: a throwaway test with diagonal wind read 23.5% low with upwind, 0.2% low with central, 1.9% low with limited, and central can go negative in strong wind |
| 2026-12-21 | Solver picks its own time step: 80% of the safe limit, worked out from the strongest wind. A rule of thumb for now; on day 2 compare 80% with 100% |
| 2026-12-21 | The leak is shared between its 4 nearest cell centres, by how close it is in each direction. Why: readings then change smoothly as the leak moves, which the leak finder needs for gradients on day 3 |
| 2026-12-21 | Solver written in PyTorch and run on many leaks at once: `c` has shape `(B, 64, 64)`. Why: the leak finder tests many guesses, and day 3 needs gradients without a rewrite. Use double precision for the exact-answer checks |
| 2026-12-22 | Project environment: conda env `aether` from `environment.yml`, Python 3.12, package installed in editable mode from `pyproject.toml`. Checked: torch 2.16.0 imports and the Mac GPU (MPS) is available |
| 2026-12-22 | Claude writes the code. Ayush focuses on concepts, how the maths becomes code, architecture, and "the ropes": how real systems are built around the code (platform, services, data, infra, AI engineering), and must be able to explain any core line. Guardrail: Ayush writes the key lines from scratch once each for the upwind flux, the Bayes update, a training step and the agent loop, as interview practice. Replaces the 2026-12-21 "we code together" row. Lessons run through the `aether-teach` skill |
| 2026-12-22 | Test first where the right answer is known: core algorithms and interfaces (`Sensors`, API, tools). Models and services are tested after; every bug fix gets a test; plots, notebooks and quick experiments get none. Why: the test is the prediction written as code and costs little; a guessed cost of 3 to 4 h over the project (not measured) |
| 2026-12-22 | C++ is a possible later extension, not MVP: (1) faster solver or numerics via pybind11, (2) inference runtimes, sensor pipelines and edge deployment. Recorded under "After the two weeks" in `docs/PLAN.md`. Revisit only once the core works, if profiling, performance needs or learning value justify it. No C++ in the current architecture |
| 2026-12-22 | One base seed for the whole repo: 42, set through `aether.seed` (`SEED`, `set_seed()`). Anything needing many seeds (scenarios, repeat training runs) derives them from 42, e.g. 42, 43, 44, so sets never repeat each other. Design choice by Ayush |
| 2026-12-22 | Words: a **border** is the line between two cells (gas never lost there); an **edge** is the end of the grid (gas crossing it is lost to clean air). Fixed meanings live in `docs/GLOSSARY.md`. Asked for by Ayush |
| 2026-12-22 | Comment only what is unconventional or not obvious (physics choices, sign conventions, tricks, magic numbers, tensor shapes). Plain code reads on its own; teaching explanations go in the journal. Asked for by Ayush |
| 2026-12-22 | Wind is stored on the borders and edges (staggered grid): `ux` has shape `(B, H, W+1)`, `uy` `(B, H+1, W)`, or a single number. Why: the flux needs wind at the border, so no averaging step; steady wind still works by broadcasting; varying wind later needs no rewrite. Wind measured at cell centres gets averaged onto borders once, outside the solver. Chosen by Ayush |
| 2026-12-22 | No check questions, quizzes or required predictions during lessons: Claude explains, Ayush asks. Guesses Ayush offers still go in the prediction table. Replaces the "Predict" step of the teaching loop. Asked for by Ayush |
| 2026-12-22 | Limited wind correction uses the one-step form: correction × (1 − C), C = \|u\| Δt / Δx, so `wind_rate` takes `dt` and forward Euler stays. Why: 1D check, smooth bump carried 40 cells: upwind 64% shape error, limited without (1 − C) squared the bump into a block, two-stage step 21%, (1 − C) 13.5%. Chosen by Ayush |
| 2026-12-22 | One time step = wind left–right, then wind up–down, then mixing (dimensional splitting), each forward Euler. Step = 80% of the tightest of Δx/max\|ux\|, Δx/max\|uy\|, Δx²/(4D). Why: moving both wind directions at once went negative with diagonal wind and no mixing even at 80% (needed 50%); two passes stayed non-negative at 100% with a sharper peak (0.998 vs 0.945). Chosen by Ayush |
| 2026-12-22 | The two wind passes swap order every step, so neither direction always goes first. Why: with wind that varies across the site the order moved 0.56% of the gas; swapping cut the lopsidedness on a mirror-symmetric test from 0.817% to 0.020%. Asked for by Ayush |
| 2026-12-22 | Words: **gas** (plain talk) and **concentration `c`** (precise) for what the solver works out; **fluid / air** only for what carries it. In `docs/GLOSSARY.md`. Asked for by Ayush |
| 2026-12-22 | Finish the day 2 leftovers (leak, scenarios, `Sensors`, Bayesian leak finder) in the same day, with no features trimmed. Overrun risk on B1 stays open and is tracked in hours. Chosen by Ayush |
| 2026-12-22 | Scenario ranges, level 1: leak x, y from 0.2 to 0.8, strength 0.5 to 2, wind speed 0.3 to 0.6 in any direction, mixing D fixed at 0.004 and known, run to t = 5 so every plume has settled. Why: a throwaway check showed wind at 0.2 still changes 5% between t = 5 and 6, while 0.3 to 0.6 settle by t = 5 (at most 1.4%); a settled map means readings can come in any order, so the sensors need no clock yet. Agreed by Ayush |
| 2026-12-22 | Seed blocks for train / validation / test / hard are added on day 4, when training data is first made. Today only `make_scenario(seed)`. Agreed by Ayush |
| 2026-12-22 | One frozen `Scenario` record holds the whole recipe (it is the hidden truth). The test loop hands it only to `SimSensors` and `score`; the finder gets only the sensors, and the wind comes from `sensors.mast_wind()`. Each scenario draws from its own generator seeded by its seed. Why: the boundary is enforced by what each function receives, like a Gymnasium environment. Agreed by Ayush |
| 2026-12-22 | Rename `Platform` to `Sensors`: `sensors.gas(x, y)` and `sensors.mast_wind()`; simulated version `SimSensors`. Why: in robotics a platform is the vehicle, and the name hid what the class does (hand out sensor readings); no code existed yet, so the rename cost only docs. In `docs/GLOSSARY.md`. Asked for by Ayush |
| 2026-12-22 | Simulated sensors: a gas reading blends the 4 nearest cells (the leak's shares run backwards); noise is normal with spread 10% of the true value plus 0.5, left unclipped; the mast wind is off by about 5% in speed and 5° in direction. Why: blending keeps readings smooth as the sensor moves; at t = 5 the median peak is 64 and 16% of the site reads above 0.5, so 0.5 acts as a detection limit near 1.5% of a typical peak. Agreed by Ayush |
| 2026-12-22 | Failed readings: a setting, default 1 in 10, and the finder is later tested at 0%, 10% and 20%. Why: a search found no published dropout rate for drone gas sensors; the real problems reported are gaps between readings, weak or shifting wind, and drift. The 10% is an assumption, not a sourced figure. Agreed by Ayush |
| 2026-12-22 | The finder's idea of sensor noise is its own setting, never read from the sensors. The plain finder uses the datasheet value (here the true 10% + 0.5, an optimistic assumption). After it works, add the noise size as one more unknown (½×, 1×, 2× the datasheet), which costs no extra solver runs because noise only changes how guesses are judged. Measured with a check where the finder starts out believing ½× or 2×. Why: on a real site the finder can't know how bad its sensor is; a wrong belief makes it overconfident (too small) or slow (too big). Agreed by Ayush |

**Proposed by Claude, not agreed**

| Topic | Proposal | Why |
|---|---|---|
| Leak finder design | 24 × 24 = 576 guessed spots over the leak box (spacing 0.025, worst grid error 0.018); 16 strengths 0.5 to 2 from one unit-strength run each; guesses on the Mac GPU in single precision, tests on CPU in double; answer = trust-weighted mean spot, spread = how sure; evenly spread 20 readings first | 576 guesses take 4.9 s per scenario on the GPU vs 31.7 s on CPU; doubling strength doubles the map exactly |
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

**2026-12-22, smearing (throwaway 1D check, assistant-written, not in the repo).** Smooth bump carried 40 cells by wind, no mixing, shape error against the exact moved bump: upwind 64.5%; limited border guess with plain forward Euler 29.2% but squared the bump into a block; limited with a two-stage step 21.3%; limited with the correction × (1 − C) 13.5% (6.0% at C = 0.8). **Limits:** 1D, one bump shape. The repo code later reproduced 13.5%.

**2026-12-22, safe step (throwaway checks with the repo solver).** Sharp block, 64 × 64, to t = 1. With mixing (D = 0.004), lesson 1's limit holds: 80% and 100% fine, 110% blows up. Diagonal wind with no mixing, both directions at once: negative gas at 80% (−0.40), safe only at 50%. Two passes (left–right, then up–down): non-negative at 100%, peak 0.998 vs 0.945. **Limits:** one shape, steady wind.

**2026-12-22, scenario ranges (throwaway check with the repo solver).** Leaks at the centre and edges of the 0.2 to 0.8 box, 4 to 6 wind directions, steady wind. Time for the gas map to settle grows as wind slows: largest change between t = 5 and 6 was 5.5% at speed 0.2, 0.1% at 0.3; between t = 4 and 5, 1.4% at 0.3. Share of cells above 1% of the peak at t = 2: median 19%, range 4% (leak near an edge, wind blowing off site) to 41%. Cost: 100 scenarios to t = 2 in 3.9 s, to t = 4 in 7.9 s (CPU, double precision). **Limits:** a handful of positions and directions, one D.

**2026-12-22, leak finder cost (throwaway check with the repo solver).** Run to t = 5, 64 × 64: 256 guesses 14.3 s CPU double, 11.2 s CPU single, 1.9 s Mac GPU single; 576 guesses 31.7 s, 13.6 s, 4.9 s. Single vs double precision: max difference 2e-6 of the peak. Strength 1.7 vs 1.7 × strength 1: difference 1.7e-16, so the map scales exactly with strength (the limiter scales too). **Limits:** one wind, one machine.

**2026-12-22, solver against an exact answer (repo tests).** Round blob, wind plus mixing, t = 0.5: error 0.73% with wind right, 0.95% diagonal (upwind alone read 23.5% low on diagonal wind on day 1). 80% vs 100% of the safe step: same accuracy (0.73% vs 0.72%); keep 80% for margin. Swapping which wind pass goes first each step: lopsidedness on a mirror-symmetric case 0.817% → 0.020%. Order made no difference with the same wind everywhere (3.6e-10). **Limits:** steady wind, no leak yet, same equations make and check the answer.

## Session log

| Date | Hours | Done | Next |
|---|---|---|---|
| 2026-12-21 | not counted | Reviewed the spec, ran the feasibility check, created `CLAUDE.md`, the coverage matrix and this log; agreed `docs/PLAN.md`; raised the LLM layer to 18 h; drafted `docs/LLM_LAYER.md` and `docs/EVALUATION.md` | Lesson 1, then the solver |
| 2026-12-21 | in the ~8 h below | Lesson 1: advection–diffusion, forward Euler, blow-up limit; agreed the five solver design choices; talked through the test setup and grid-search leak finder; journal pages 01–04 with diagrams | Day 2: code the solver |

| 2026-12-22 | ~8 (with lesson 1, split not confirmed) | Project setup (env, pyproject, gitignore), `aether-session` and `aether-teach` skills, repo rules (Claude writes code, test first, seed 42, glossary, comments, no check questions); solver: mixing, limited wind with (1 − C), two-pass time stepping that swaps order, `safe_dt`, `run`; 17 tests; journal pages 05–07 | Leak, scenarios, `Platform`, Bayesian leak finder; then day 3 |

## Journal

Our shared student notes, newest day first. Short, plain English, one entry per day. Claude drafts the first three parts; "Ayush's notes" is his own words, and Claude never fills it in or edits it. Full pages on single concepts go in `docs/journal/`.

### Day 2, Tuesday 22 December 2026: setup and the solver

**What we did**
- Set up the project: conda env `aether`, `pyproject.toml`, `.gitignore`.
- Built two skills: `aether-session` (start and end) and `aether-teach` (the lesson loop and "the ropes").
- New way of working: Claude writes the code; Ayush owns concepts, maths → code, design calls and system design. Four interview reps stay.
- Repo rules: test first where the answer is known, seed 42, border vs edge, comment only the unusual, no check questions.
- Built the solver: mixing, wind (upwind, then the limited correction), and time stepping. 17 tests pass.

**How it happened**
- Ayush chose to store wind on the borders (staggered grid), the two-pass time step and swapping the pass order.
- Ayush asked "why does one direction get the first go?" Measuring it showed order matters a little (0.56%) when wind varies, so we swap each step.
- Flux came in without a plain picture first and confused Ayush; it took a bank-transfer example to land.
- Claude said "65 borders"; it is 63 borders plus 2 edges. That started the border/edge glossary.
- "The ropes" first came out as coding habits; Ayush meant system design, so the skill was rewritten.
- The journal wasn't kept up as we went until Ayush asked.
- Repeated quick-check questions got in the way ("I'm busy trying to understand"); dropped for good.
- **1 − C took about 15 replies.** Claude kept adding new angles and numbers, drew two visuals that made no sense and read a slice right to left. Ayush ended about 60% clear.
- Testing the safe step found a real bug: diagonal wind with no mixing went negative even at 80%.

**Key learning points**
- **Flux = gas crossing one border per second.** What leaves one cell arrives in the next, so the total only changes at the edges.
- **Every term ends the same way:** change = in − out (`_net_inflow`). Each term only has to say how much crosses each border.
- **Upwind takes gas from where the wind comes from.** `[10, 4, 2]`, `u = 0.5` → changes `−5, +3, +1`.
- **Keeping the total right ≠ being right.** Central kept the total but failed the hand examples.
- **Smearing:** upwind sends the whole cell's value ahead, so plumes come out too wide. A smooth bump carried 40 cells was 64% off.
- **The fix sends the average of the slice that actually leaves.** `12, 10, 4`, 40% of the cell crosses → send 9.1, not 10. Error 64% → 13.5%.
- **A cell stores one number;** the guess of what's inside it is rebuilt each step and thrown away.
- **C = how far gas moves in one step, in cells:** `u Δt / Δx`. `C = 1` is the safe limit.
- **Two moves from one cell at once can overdraw it.** Doing left–right then up–down means the second sees what's left.
- **The solver matches an exact answer:** a blob slides by `u t` and widens by `2Dt`; error under 1%.
- **The test is the prediction written as code.** Break the code on purpose to check a test can fail (mutation testing).

**Still fuzzy / to come back to**
- Why `1 − C` gives the slice's average (about 60%). Clean version: `docs/journal/06-wind-solver.md`, "1 − C, the clean version".
- From day 1, still open: double the wind, same leak. Does a downwind sensor read higher, lower or the same?
- How the error score becomes "how sure we are" (Bayes, next).

**Ayush's notes**
-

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
