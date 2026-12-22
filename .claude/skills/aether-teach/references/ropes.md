# The ropes: how real systems are built

How companies (robotics, self-driving, AI platforms) build the system around code like ours. Each rope takes the piece we just built and shows its real version: where it runs, how it is deployed, scaled, watched and how it fails, which tools teams use, and what AETHER would need to get there.

A starting list by build, not a script. Tie each rope to the piece we just built.

## B1 physics, `Platform`, first service (days 2–3)

- **Ports and adapters.** `Platform` is a port; the simulator, recorded data and a drone are adapters. The core never knows which one it talks to.
- **Simulation in the loop.** How robotics teams test against simulators, replayed logs and real hardware, in that order. Why sim-to-real gaps happen.
- **Where compute runs.** Laptop, GPU, cluster, edge chip. Batching on one GPU before spreading over machines.
- **API contracts.** Typed request and response schemas, versioning, why the contract outlives the code behind it.
- **Sync or async.** A leak search takes seconds: request → job queue → worker → status. When to use each.
- **Storage by access pattern.** Records in a database (SQLite now, Postgres later), big arrays in object storage, truth in a separate store.
- **Config as data.** One versioned config per run, not settings scattered through code.

## B2–B5 learned models (days 4–9)

- **Data pipelines.** Generate, validate, version and document datasets. Reproducible from a config and seed.
- **Experiment tracking.** Every run's config, code version, data version and metrics in one place (MLflow, Weights & Biases).
- **Training infrastructure.** Checkpoints, resuming, mixed precision, one GPU to many (data parallel).
- **Model registry and lineage.** Which data and code made this model, and who approved it.
- **Evaluation as a gate.** The held-out scenarios run automatically; a model ships only if it beats the baseline.
- **Surrogate models in industry.** How engineering-AI companies use learned models to replace slow solvers, and how they check them.

## B6 sensing policy (days 10–11)

- **Sense–plan–act loops.** Latency budgets, what happens when a step is late or fails.
- **Safety and fallback.** A learned policy with a classical fallback and hard limits it cannot cross.
- **Scenario testing at scale.** Thousands of simulated scenarios as regression tests, as self-driving teams do.

## B7 shrink and serve (days 12–13)

- **Edge or cloud inference.** What runs on the drone versus the server, and why (latency, bandwidth, power).
- **Model optimisation for serving.** Quantisation, distillation, export formats (ONNX, TorchScript).
- **Containers.** One image that runs the same everywhere (Docker).
- **CI/CD.** Tests and evals on every change; deploy only from green builds (GitHub Actions).
- **Observability.** Logs, metrics and traces; p50/p95 latency; alerts on what users feel.
- **Scaling and failure.** Horizontal scaling, timeouts, retries, idempotency, back-pressure, graceful degradation.

## B8 LLM layer (days 3, 8, 11, 12)

- **The AI engineering stack.** LLM, tools, retrieval, memory, guardrails, evals, tracing: what each layer does.
- **Tool calling and MCP.** Typed tools, least privilege, a standard protocol so any client can use them.
- **RAG pipeline.** Chunk, embed, index, retrieve, rerank. When a vector database is worth it over SQLite.
- **Evals in CI.** A fixed question set scored on every prompt or model change.
- **Cost and latency budgets.** Token limits, caching, routing small questions to small models.
- **Security.** Prompt injection, secrets handling, never letting tool output act as instructions.

## Any time

- **Design docs and decision records.** How teams agree on a design before building it.
- **The system design interview method.** Requirements → rough numbers → API → data → scale → failure modes.
- **Repo and package boundaries.** What depends on what, and why the core must not import the adapters.
