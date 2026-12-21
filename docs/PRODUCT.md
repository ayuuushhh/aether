# What we are building (draft, to agree)

**In one sentence:** a web app that runs on your Mac, where you ask in plain English to find a gas leak in a simulated site, watch it choose where to measure, and get the likely leak location, how sure it is, and the evidence.

**Who it is for:** we imagine a safety engineer investigating a site. In practice it is for Ayush to learn from, demo and discuss in interviews.

## How we position it (agreed 21 December 2026)

**AETHER is a solid prototype of the decision-making brain for physical AI: it works out what is happening in a physical space, knows how unsure it is, and decides where a sensor or drone should look next.** Gas leaks are the first use.

**Why it could grow**

| Stage | What takes the readings | What it would prove |
|---|---|---|
| Now | Simulated sensor | The brain works, tested fairly |
| Next | Recorded real gas data | It copes with real, messy measurements |
| Later | A drone simulator, with flight and battery limits | Its choices can be flown |
| Later still | A real drone, in supervised trials | It works outside a computer |

The same loop (estimate, uncertainty, next measurement) could suit other problems, such as radiation, heat or water pollution. Each needs its own physics model and tests.

**How we talk about it**
- Say: "a working prototype, tested in simulation, designed so a drone could take the readings."
- Do not say: "finds real gas leaks", "drone-ready" or "novel", unless we have evidence for it.
- Lead with the result and its limits. The scope is the second sentence, not the first.

## The headline question (agreed 21 December 2026)

**When the wind keeps changing and we only measure it at one point, can a learned model find the leak in fewer readings than the classical method?**

This is closer to a real site than perfect wind knowledge, and we do not know the answer. A clear "no" with reasons is also a good result.

Second result: how accurate and how fast is the leak search with a neural operator instead of a solver?

## The demo, start to finish (about 5 minutes)

| Step | You do | AETHER does | What it proves |
|---|---|---|---|
| 1 | Open a site it has never seen | Shows the map and wind; the leak is hidden | Unseen scenario |
| 2 | "Find the leak in Zone B with 20 readings" | Turns it into a typed request and asks you to confirm | LLM, ontology, guardrails |
| 3 | Watch | Takes readings one at a time, along a route that avoids long trips; updates the gas map, likely leak area and uncertainty | Inference, adaptive sampling |
| 4 | Wait for it to stop | Stops when it is sure enough or the budget runs out, and says which | Uncertainty |
| 5 | "Where will the gas be next?" | Shows a forecast | Forecasting |
| 6 | "Why did you measure there? How sure are you?" | Answers from saved records, with sources | Agent, RAG, knowledge graph |
| 7 | "Compare with random readings" | Shows this run, and results over all test scenarios | Honest evaluation |
| 8 | Click "Reveal the truth" | Shows the real leak, clearly labelled as the evaluation view | It was right, or how far off it was |

## What is inside the product, and what is an experiment

Not all 29 concepts need to be inside the app. Forcing them in would make it worse.

| In the product | In the experiment report |
|---|---|
| Simulator and sensors | PINN |
| Leak and field estimate with uncertainty | Diffusion and flow matching |
| Adaptive sampling with travel cost | Contrastive and self-supervised pretraining |
| Forecaster | Mini VLM and mini VLA |
| LLM agent, tools, ontology, RAG | Imitation learning and RL |
| SQLite records, API, web page | Distillation, quantisation, distributed training |

An experiment moves into the product only if it beats the current version on the same tests. Until then, the classical method does that job, so the product always works.

## Done means all of these are true

**It works**
- [ ] A fresh clone starts with documented steps and runs the whole demo on an unseen scenario.
- [ ] The same investigation runs without the LLM, with identical scientific results.
- [ ] A stopped investigation can be resumed after a restart.

**It is honest**
- [ ] The solver passes its checks against known answers.
- [ ] Readings needed is reported for every strategy over the full test set, whoever wins.
- [ ] 90% intervals contain the truth about 90% of the time, or we report how far off they are.
- [ ] Hidden truth appears only in the labelled evaluation view.

**The LLM side holds up**
- [ ] Scores are recorded for the full eval set in `LLM_LAYER.md`.
- [ ] Every number in an answer traces back to a saved record.
- [ ] It says "I don't know" when the evidence is missing.

**Ayush can explain it**
- [ ] All 37 topics have an honest status, and each finished concept has its journal page.
- [ ] Ayush can walk through the demo and explain each part without notes.

## Smallest version we would still call finished

If time runs short: steady and changing wind (no obstacles), the classical estimate, adaptive sampling, a simple forecast, one plain web page, and the agent with its tools and RAG. Learned models then live in the report.

## What it is not

Not tested on real gas or real sites, no robot flight, not a safety tool, one leak at a time, 2D only, one user, running locally.
