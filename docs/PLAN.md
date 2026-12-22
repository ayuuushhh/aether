# Detailed plan (agreed 21 December 2026)

Day 1 is Monday 21 December 2026; day 14 is Sunday 3 January 2027. Total: 82 h (raised from 79 on 21 December to add two upgrades).
No self-ratings were given; we adjust depth and hours as we go.

## Schedule

| Day | Date | Hours | Work | Done when |
|---|---|---|---|---|
| 1 | Mon 21 Dec | 2 | B1 2: advection–diffusion maths, stability, solver design | Ayush can explain each PDE term and predict when the solver blows up |
| 2 | Tue 22 Dec | 6 | B1 6: solver, noisy sensors with dropout behind `Sensors`, held-out scenarios, Bayesian source inference | Solver matches a known exact solution; source found from readings |
| 3 | Wed 23 Dec | 5 | B1 3: baseline service, gradients through the solver. B8 2: ontology and storage design | **Checkpoint A:** one request in, a source estimate with uncertainty out, saved with its links |
| 4 | Thu 24 Dec | 6 | B1 1: small PINN. B5 5: add gusts and obstacles, make training data, neural operator | Operator beats "nothing changes" on held-out scenarios |
| 5 | Fri 25 Dec | 3 | B5 2: rollouts and world model. Buffer 1 | Error plotted against forecast horizon |
| 6 | Sat 26 Dec | 6 | B4 6: conditional diffusion, then a short flow matching comparison | Samples agree with the sensor readings; both compared at equal compute |
| 7 | Sun 27 Dec | 7 | B5 2: leak search that also guesses the wind, using the solver, then the neural operator. B2 4: encoder, small masked and contrastive experiments. B3 1: cross-attention, the idea and the maths | Leak search compared with solver and operator, for speed and accuracy; pretrained encoder compared with training from scratch |
| 8 | Mon 28 Dec | 7 | B3 3: build cross-attention, then fusion into a model that outputs the leak and its uncertainty. B8 4: pick the local LLM, typed tools, hand-written agent loop | **Checkpoint B:** first answer to the headline question; the agent runs one investigation |
| 9 | Tue 29 Dec | 7 | B3 1: mini VLM. B6 6: adaptive sampling, imitation, action prediction | Readings needed, by strategy |
| 10 | Wed 30 Dec | 7 | B6 5: travel cost, mini VLA, RL. B8 2: knowledge graph queries | Policies compared in closed loop, by readings and by distance; "which readings support this?" answered from links |
| 11 | Thu 31 Dec | 6 | B8 5: RAG with three search methods, MCP server. B3 1: hybrid leak finder | Search methods compared on a fixed question set; classical, learned and hybrid compared on the same scenarios |
| 12 | Fri 1 Jan | 6 | B8 5: memory, guardrails, tracing, agent and RAG evals. Buffer 1 | **Checkpoint C:** results identical with the LLM swapped out; eval scores recorded |
| 13 | Sat 2 Jan | 7 | B7 5: distil, quantise, speed up, distributed run, serve. Write-up 2 | Small model served behind the day 3 interface |
| 14 | Sun 3 Jan | 7 | Write-up 5: demo and final deliverables. Buffer 2 | A fresh clone reproduces the demo |

Long training runs go overnight on the Mac mini. The journal entry for each concept is written the day it is done, inside that build's hours.

**If a checkpoint slips**
- **A (day 3):** finish the baseline service first; the ontology moves to day 4.
- **B (day 8):** stop adding models and compare what works; the agent uses the classical baseline.
- **C (day 12):** fix the swap test and evals before starting any day 13 work.

## Physical scenario

- 2D site, side length 1, on a 64 × 64 grid. One leak with unknown position and strength.
- **Level 1 (baseline):** steady wind, open ground.
- **Level 2 (headline tests):** wind that changes over time, measured at one point only.
- **Level 3:** obstacles, with wind that flows around them without creating or destroying gas.
- Sensors: point readings with noise and dropout, plus a noisy, partly blocked gas camera.

Level 3 is the riskiest part of the simulator. If it is not working by the end of day 4, we continue on level 2.

## Interfaces that stay fixed

- `Simulator`: scenario → field over time. Holds the hidden truth.
- `Sensors` (named `Platform` until 22 Dec): `gas(x, y)` → a gas reading at that spot, with its position, time and noise level, or "no reading". Also `mast_wind()`: wind at one fixed spot. Simulated now (`SimSensors`); recorded data or a drone could replace it later. The simulated one asks the `Simulator`, and passes on only the noisy reading.
- `Estimator`: readings → field estimate, uncertainty, source estimate.
- `Forecaster`: field and wind → future fields.
- `Policy`: current estimate, current position and remaining budget → next reading location.
- `Investigation`: saved state, readings, decisions and results.

New models plug into these. The LLM only reaches `Investigation`, through typed tools.

## LLM layer (B8, 18 h)

| Piece | Hours | What we build and measure |
|---|---|---|
| Ontology and knowledge graph | 4 | Typed things (site, sensor, reading, estimate, model, investigation) and their links; queries such as "which readings support this estimate?" |
| Agent and tool calling | 4 | The loop by hand, with typed and limited tools; agent compared with a fixed workflow on the same tasks |
| RAG | 4 | Keyword, meaning-based and combined search; how often each finds the right passage; answers carry their sources |
| MCP, memory, guardrails, tracing | 3 | Tools exposed over MCP, resumable runs, budget limits, a log of every tool call |
| LLM evals | 3 | Tool choice, bad inputs, tool failures, missing evidence, source accuracy, budget compliance, latency |

Design, tools and evals: `LLM_LAYER.md`. Agree the list of public documents with Ayush before downloading anything.

## How we judge it

- **Headline question:** when the wind keeps changing and we only measure it at one point, can a learned model find the leak in fewer readings than the classical method?
- **Measured by:** readings needed to find the leak to within 5% of the site width.
- **Where to measure:** random and evenly spread readings, against uncertainty-guided and learned policies.
- **How to estimate:** the classical Bayesian method, learned models, and a hybrid where the learned model suggests likely leaks and winds and the classical method checks them.
- A learned model losing to the classical method is a valid result, and we report it.

Scenario sets, metrics and fairness rules: `EVALUATION.md`.

## Product scope

**In:** API, a simple dashboard, natural-language requests, comparison view, labelled truth view.
**Out:** 3D, several leaks, robot flight or path planning, real data, a polished interface.

## Final deliverables (day 14)

- Working simulated demo that runs from a fresh clone
- Architecture overview with a diagram
- Experiment report, including what did not work
- Learning journal, one entry per concept
- CV bullets and a LinkedIn draft, each backed by a recorded result
- Interview talking points and possible IRP questions

Journal entries are written as we go, so day 14 is mostly assembling. If time is short, the LinkedIn draft goes last.

## After the two weeks

Replay AETHER on real controlled gas release data. Check the data's format and licence first. Not part of the 82 hours.

**C++, possible later extensions.** Not in the MVP or the current architecture. Revisit only once the core system works, and only if profiling, a performance need or clear learning value justifies it.

1. **Scientific computing:** speed up the PDE solver or other slow numerical parts, called from Python through pybind11.
2. **AI systems engineering:** fast inference runtimes, sensor-processing pipelines, concurrency and lean edge deployment.

Note: PyTorch already runs its maths in C++ and Metal, and on day 1 a batched solver ran 1,000 leaks in about 0.7 s. So the case for (1) needs a profile that shows Python itself is the slow part.

## Machines

- **MacBook Pro (M4 Pro, 24 GB):** development and the local LLM.
- **Mac mini (16 GB):** overnight training and serving.
- **Colab Pro:** only when a run is too slow locally; never needed for the demo.
- Use a project environment with a pinned Python version, chosen on day 2 after checking PyTorch supports it. The system Python is 3.14.

## If we fall behind

Shrink in this order, and record each one. No concept is dropped without Ayush agreeing.

1. Obstacles (stay on level 2)
2. Dashboard (use notebook plots)
3. MCP (one small example)
4. RL (smallest working example)
5. Mini VLA (action accuracy only)
6. Operator inside the leak search (a few scenarios only)
7. Hybrid (a few scenarios only)

Protected: the baseline, held-out tests, the ontology, agent and RAG work, and going through the core algorithms together.
