# AETHER — Project charter and Claude Code handoff

**Status:** product direction agreed by Ayush, 21 December 2026. Architecture and implementation details remain subject to collaborative design review.

## 1. Vision

AETHER is an AI-powered physical investigation platform that reconstructs, predicts and actively explores uncertain physical environments using scientific ML, multimodal learning and autonomous decision-making. An ontology-grounded language interface enables users to query, configure and execute investigations through governed tools and workflows.

The first application is simulated industrial gas dispersion and leak investigation. This is a focused vertical slice of a broader ambition: intelligence that can observe, understand, predict and investigate physical systems. It is not a claim that the MVP generalises to arbitrary physical systems.

The project is an intensive two-week research engineering and modern applied AI engineering programme (70–90 hours, with 79 hours as the current planning target). It precedes, but is not, Ayush's Imperial MSc IRP. The project must ship as a usable demonstrator and develop genuine understanding, not merely accumulate features.

## 2. Product

A user investigates an unknown gas source in a simulated environment using sparse, noisy observations. They should be able to:

- Reconstruct an estimated physical field from available measurements.
- Forecast the field under specified physical conditions.
- Infer the source location and report uncertainty.
- Select the next measurement using an explicit sample-efficiency objective, and update the estimate as new measurements arrive.
- Compare investigation methods, explore simulated scenarios, inspect evidence and understand model limitations.

The initial environment should be deliberately simple enough to validate and reproduce, with sensor noise and dropouts. Start with a small 2D advection–diffusion problem; complexity, geometry, source count, sensor types and visual realism are open design decisions. Do not expose hidden ground truth to inference models or agents. Show ground truth only in explicitly labelled evaluation/debug views.

A strong demo shows a previously unseen simulated scenario, a sparse initial observation set, an estimate and uncertainty map, successive measurement decisions, and a quantitative comparison with a simple baseline. A user can also configure or interrogate the investigation through natural language and inspect the resulting tool execution. A mobile inspection sensor may improve the demonstration but its necessity and complexity must be reviewed before committing.

## 3. Architectural decision: distinct control layers

```
Human user
   |  Natural-language request / dashboard
   v
LLM-based operational interface
   |  Typed, authorised actions and queries
   |  Agent workflows / MCP tools / ontology
   v
Deterministic investigation orchestration
   |  Validated configuration, state, lifecycle
   v
Scientific inference, prediction and decision-making
   |  Physics solver, learned models, uncertainty, sampling policy
   v
Simulated physical environment and observations
```

**The LLM is not the physical controller.** Do not use it to solve the PDE, invent uncertainty estimates or directly select low-level physical measurements in place of a validated algorithm. Keep numerical decisions and physical control grounded in reproducible algorithms or evaluated learned policies.

The LLM may be agentic at the operational/workflow level. For example, it can interpret a request such as "investigate Zone B with a budget of 20 measurements", resolve objects in the ontology, form a typed investigation request, invoke the appropriate workflow, retrieve evidence and explain its findings. It can also compare model runs or query provenance. It must not fabricate scientific conclusions or bypass numerical validation.

Keep routine workflows deterministic (e.g. validate inputs → run inference → assess uncertainty → acquire observation → update → stop under explicit criteria). Use agentic tool selection only where flexible user intent or nonstandard investigative questions make it useful. The product must remain operable without an LLM.

Use a lightweight, explicit domain ontology for entities, relationships, provenance and permitted operations: environment, sensor, measurement, physical field, scenario, model, investigation, hypothesis and result are candidate concepts, not a final schema. Represent and query relationships in a meaningful knowledge-graph exercise; choose storage only after assessing actual requirements. Use retrieval to ground answers in model cards, experiment results, domain documentation and investigation records. Memory means explicit, persisted session/investigation state and provenance, not an unbounded prompt transcript.

Expose a small set of typed tools, including via MCP where useful. Candidate actions include starting/configuring investigations and queries for observations, estimates, forecasts, uncertainties and comparison results. Apply schema validation, tool permissions, confirmation where appropriate, budget limits, audit trails and evidence attribution. A user-facing dashboard should show field estimates, forecasts, uncertainty, investigation progress and evaluation results; visualise the decisions rather than manufacturing an impressive animation.

## 4. Research engineering curriculum (all 29 original concepts)

Maintain a living coverage matrix. Every concept must receive explicit, practical treatment, but not equal depth or necessarily inclusion in the critical product path. Label each as core implementation, bounded experimental implementation, adaptation, or integration. Do not silently omit concepts or claim that an API or library's internals count as personal implementation.

| Theme | Concept | Candidate application or connected experiment |
|---|---|---|
| Representation | Embeddings | Encode observations and physical states; explore latent-space structure. |
| Representation | Contrastive learning | Compare matched versus mismatched observations or views of a shared state. |
| Representation | Self-supervised learning | Learn representations via masked/reconstruction or predictive objectives. |
| Multimodal | Vision encoders | Encode genuine observable visual inputs (not privileged simulated ground truth). |
| Multimodal | Cross-attention | Compare attention-based interactions between visual and other observable modalities. |
| Multimodal | Modality fusion | Compare visual/numeric/linguistic fusion against single-modality baselines. |
| Multimodal | VLMs | Implement a miniature image–language alignment or conditioned model with an explicit training objective. |
| Multimodal | VLAs | Extend a miniature vision/language model to predict a constrained simulated sensing action; compare with the validated scientific controller, not replace it. |
| Generative | Diffusion | Bounded conditional field reconstruction or prediction experiment. |
| Generative | Flow matching | Small experiment using a shared generation target and meaningful objective. |
| Generative | Autoregressive modelling | Predict future physical states sequentially, examining rollout error. |
| Generative | World models | Learn state dynamics and test held-out multi-step predictions. |
| SciML | PINNs | Train using the appropriate PDE residual and initial/boundary constraints; compare with reference. |
| SciML | Neural operators | Experiment with function-to-function physical prediction across varying inputs. |
| SciML | Differentiable simulation | Differentiate a small physical process through the numerical computation. |
| SciML | Inverse problems | Infer unknown source parameters from incomplete observations. |
| Decision-making | Reinforcement learning | Minimal reward-based sensing-policy experiment against simple reference policies. |
| Decision-making | Imitation learning | Learn from demonstrations generated by a reference sampling policy. |
| Decision-making | Action prediction | Evaluate action predictions separately from closed-loop outcomes. |
| Efficiency | Quantisation | Measure size, latency and error trade-offs on a suitable model. |
| Efficiency | Knowledge distillation | Compare a compact student against a teacher and independently trained baseline. |
| Efficiency | Adaptive sampling | Study observation/collocation selection and error versus measurement/computation budget. |
| Efficiency | Inference optimisation | Benchmark a measured, targeted optimisation against a reproducible baseline. |
| Systems | LLMs | Natural-language operational interface, structured intent and evidence-grounded explanations. |
| Systems | RAG | Retrieve relevant investigation evidence and documentation with provenance. |
| Systems | Agents and tool calling | Governed, typed invocation of meaningful tools and workflows. |
| Systems | Evaluation | Model metrics, ablations, robust scenario suites and agent/workflow tests. |
| Systems | Distributed training | Small reproducible data-parallel demonstration including synchronisation and overhead. |
| Systems | Model serving | Serve at least one trained model behind a stable interface. |

The expanded AI engineering curriculum additionally covers explicit ontology/semantic modelling, knowledge graphs, MCP, deterministic versus agentic workflows, persistent state/memory, guardrails, observability and system-level evals. These are real design concerns, not decorative badges.

A numeric-sensor-only model is not a VLM. A learned predictor is not automatically a diffusion model, and a physics controller is not automatically a VLA. Where the appropriate full-scale implementation is infeasible, make a mathematically meaningful miniature exercise on the shared simulated problem and accurately describe it. If the full curriculum cannot fit, identify the actual trade-off explicitly and ask Ayush rather than quietly dropping it.

## 5. Research question and evaluation

Candidate question: Can physics-aware inference and uncertainty-guided sensing reconstruct and predict an evolving physical environment with fewer observations than simple reference sampling strategies?

This is a hypothesis, not a result or a novelty claim. Finalise it after baseline experiments and literature review. Compare conventional numerical/reference methods and simple learned baselines before complex models. Use a common held-out scenario suite with varied physical parameters, noise, dropout and generalisation conditions, avoiding train/test scenario leakage. Report multiple seeds where feasible.

Candidate metrics: field reconstruction error; source localisation error; forecast error by horizon; uncertainty calibration and interval coverage; observation budget to reach an agreed error threshold; runtime, model size and inference latency. Compare measurement count on equal-task conditions. Record any failures, assumptions, compute costs and limitations. Do not claim real-world reliability, emissions savings or operational readiness from simulation.

For the operational layer, evaluate structured intent accuracy, valid tool selection/execution, handling of bad inputs and tool failures, evidence attribution, policy/budget compliance, abstention when evidence is insufficient, and latency. Test that scientific results are unchanged by substituting the LLM with a deterministic API client.

## 6. Time and shipping strategy

The existing Claude Code plan has 79 core hours and a working baseline service by day 3, with better models behind the same interface passing the same held-out tests before promotion. Preserve the baseline-first, progressive shipping principle.

Reassess the hours now that applied AI engineering is a first-class goal. A provisional planning envelope, not an agreed schedule, is 40 hours for scientific/model engineering, 30 for applied AI/systems, and 9 for evaluation, documentation and shipping, with evaluation embedded throughout. Challenge that allocation against the existing 29-concept plan; avoid double-counting work and protect the end-to-end vertical slice. Identify what is core, what is a miniature exercise, and what is stretch. A polished UI must not consume time reserved for learning or experimental validity.

Suggested milestones:
- Baseline end-to-end service: physical simulation, observations, an inference/reference method, evaluation and API.
- Scientific capability: progressively improved reconstruction, prediction, uncertainty and sensing policies; each compared fairly.
- Operational capability: ontology, persisted investigation state, deterministic workflow, typed tools, language interface, MCP and evals.
- Final integration: reproducible demonstration, architecture diagram, experimental report, learning journal and honest portfolio material.

## 7. Compute and engineering constraints

Available: MacBook Pro (24 GB unified memory), Mac mini (16 GB unified memory), standard Colab Pro (availability not guaranteed). Prefer portable PyTorch; benchmark CPU/MPS/CUDA selectively. The laptop is provisionally for development, the mini for background experiments/serving, and Colab only when worthwhile. The two Macs do not pool GPU memory.

Use a meaningful small distributed-training experiment (local or two-host CPU if GPU distributed training is impractical), comparing synchronisation and overhead against a single-process baseline. Avoid building a cluster. Obtain agreement before network exposure, security-setting changes, paid compute or infrastructure installation. Prefer a free local LLM as a provisional default; benchmark latency and capability before choosing it. Keep the repo private during initial development unless Ayush decides otherwise.

Keep a single reproducible repository: modular code, testable boundaries, seeded scenario generation, configs, dependency management, experiment and checkpoint handling, model serving, evaluation, documented interfaces, provenance and lightweight observability. Keep credentials, large data and model weights out of Git.

## 8. Collaboration and completion standard

Act as a senior research engineer and mentor. Ayush writes/understands core algorithms; Claude Code may scaffold, write tests and help debug. Do not implement substantial algorithms on his behalf before teaching the mathematics, intuition, inputs/outputs, tensor shapes, objectives, gradients, trade-offs and alternatives. Challenge weak designs.

For each curriculum concept, record the problem, mathematical/algorithmic formulation, exercise, system connection, experiment/evidence, learning, limitations and status. Mark complete only when Ayush can explain it, identify its implementation, defend results and name limitations. Distinguish personal work from integrations and assistant-generated scaffolding.

Deliver: functioning simulated-only product, reproducible experiments, architecture overview, demo, technical learning journal, evidence-backed CV bullets and LinkedIn announcement, interview discussion points and candidate IRP research questions. Do not optimise the design for any single employer or claim research novelty without evidence. Keep the use case industrial/environmental investigation.

## 9. Immediate next step for Claude Code

Ayush has confirmed AETHER as the product direction. Do not restart the three-way concept selection, but do critically reconcile this charter with the existing conversation and plan. No implementation is authorised merely by this document.

1. Confirm the understanding of the revised product and layered architecture.
2. Reconcile the 29 original concepts AND expanded systems curriculum against the 70–90 hour budget; identify unrealistic combinations, genuine prerequisites and any potentially forced components. Propose a revised 79-hour core plan and prioritised stretch scope.
3. Reuse existing context. The outstanding inputs from your conversation are Ayush's 0–3 self-ratings for transformers from scratch, diffusion training, RL, PDE solvers, PINNs, distributed training, model serving and LLM tool calling; and the start date. Ask only for those and any other materially unresolved decisions.
4. Present proposed data, physical scenario, baseline, interfaces, evaluation criteria and product scope, with trade-offs and an explicit record of confirmed versus provisional choices.
5. Wait for Ayush's approval before writing substantial implementation. Keep subsequent implementation aligned with the agreed charter; document deviations.

The project name is AETHER. This charter is the source of truth for product intent, not an excuse to freeze unvalidated architecture.
