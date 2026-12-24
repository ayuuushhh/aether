# Aether agent: design specification

| | |
|---|---|
| **Scope** | The natural-language layer: ontology, tools, agent loop, retrieval, guardrails and evaluation |
| **Status** | Draft. Ontology version 1 is implemented; everything else is planned for days 8 to 12 |
| **Related** | [Architecture](ARCHITECTURE.md), [plan](PLAN.md#llm-layer-b8-18-h), [evaluation protocol](EVALUATION.md) |

## 1. Responsibilities

The agent converts a request into a validated action, and saved results into an answer with evidence. It does not solve the physics, choose a measurement position, produce an uncertainty or have access to ground truth.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/agent-dark.svg">
  <img alt="Aether agent, planned. The language model asks a dispatcher for tools; the dispatcher checks arguments, records and budget; tools read the investigation record, search documents or start the fixed workflow. No path leads to ground truth" src="assets/agent-light.svg" width="100%">
</picture>

**Figure 1.** The language model reaches data only through the dispatcher. Ground truth is absent because no path to it exists. Only the investigation record is implemented.

**Fixed workflow or agent.** The investigation is a fixed workflow: validate, estimate, choose, measure, update, stop. The steps are known in advance and use no language model. The agent serves open-ended questions whose steps are not known, such as "why did run 7 perform worse than run 5?"

## 2. Ontology

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ontology-dark.svg">
  <img alt="Ontology graph. Implemented: readings and estimates are part of an investigation; an estimate uses readings and is made by a model. Planned: sensors, decisions and documents, with their links" src="assets/ontology-light.svg" width="100%">
</picture>

**Figure 2.** Record types and links. Version 1 is solid. Site, zone, landmark, obstacle and forecast are planned and have no agreed links yet.

| Link | Question it answers | Version |
|---|---|---|
| Reading `part_of` Investigation | What was measured in run 7? | 1 |
| Estimate `part_of` Investigation | What did run 7 conclude? | 1 |
| Estimate `uses` Reading | Which readings support this? | 1 |
| Estimate `made_by` Model | Which method produced it? | 1 |
| Reading `taken_by` Sensor | Which sensor produced this? | Planned |
| Decision `based_on` Estimate | What was believed when choosing? | Planned |
| Decision `led_to` Reading | What did that choice yield? | Planned |
| Document `describes` Model | What are its known limits? | Planned |
| Estimate `replaces` Estimate | How did the estimate change? | Planned |

Links are recorded by code as events happen; the language model never infers one. Spatial relations such as "near Tank 4" are computed from coordinates, not stored.

### Versioning

| Version | When | Adds |
|---|---|---|
| 1 | Built 24 December, [`ontology.py`](../src/aether/ontology.py) | Investigation, Reading, Estimate, Model |
| 2 | Day 4 | Obstacle, Forecast |
| 3 | Day 8 | Decision, with its recorded reason |
| 4 | Day 11 | Document |
| Undated | When a feature needs them | Site, Zone, Landmark, Sensor |

- **Single definition.** Permitted types and links live in one versioned file. Database checks use it today; tool descriptions will be generated from it.
- **Additive by default.** A new link type is a new permitted value, and new fields are optional, so old records remain valid.
- **Breaking changes** need a conversion script and a backup. One saved run per version is kept as a test.
- **History is preserved.** A better estimate is a new record that `replaces` the old one.
- **Admission rule.** A type is added only when it answers a named question. The model may suggest one; a person approves it.
- **Regression.** The agent evaluation is rerun after each version, because names and descriptions change model behaviour.

## 3. Tools

| Tool | Access | Contract |
|---|---|---|
| `resolve_place(text)` | Read | A place ID, several candidates, or "not found" |
| `get_investigation(id)` | Read | Settings, status, budget used |
| `get_estimate(id, step)` | Read | Source, uncertainty, model |
| `get_evidence(estimate_id)` | Read | Linked readings and decisions |
| `compare_runs(ids)` | Read | Differences computed in code |
| `search_documents(query)` | Read | Ranked passages with sources |
| `start_investigation(zone_id, budget, strategy)` | Act | Requires confirmation by a person |
| `continue_investigation(id)` | Act | Stays within the original budget |

Deliberately not offered: raw SQL, ground truth, choice of measurement position, and editing of results.

## 4. Agent loop

The loop is written by hand before any framework is used.

1. Send the request and tool definitions to the model.
2. If the model requests a tool, validate the arguments, run it and return the result.
3. Repeat until the model answers or reaches the limit of 8 tool calls.

**Ablation.** The same tasks run through the agent and through a keyword router. Success, tool calls and latency are compared. If the agent offers no advantage on open-ended questions, that is reported.

## 5. Retrieval

| Aspect | Design |
|---|---|
| **Corpus** | Journal, model cards, experiment results, and an agreed list of public documents on gas dispersion |
| **Methods compared** | BM25, embeddings with cosine similarity, and rank fusion of both |
| **Question set** | About 30 questions with a known passage and 10 with no answer in the corpus, written before tuning |
| **Metrics** | Recall in the top 5, rank of the correct passage, support for the cited claim, correct refusals |

Retrieval serves text. Exact values come from the database through tools.

## 6. Safety and observability

| Control | Mechanism |
|---|---|
| **Ground-truth isolation** | Held in a separate file that no tool can reach |
| **Input validation** | Typed arguments; record IDs must exist |
| **Authorisation** | Actions need confirmation; budgets cannot be exceeded |
| **Prompt injection** | Retrieved text and tool output are data; instructions inside them are never followed |
| **State** | Investigations persist in the database; chat history is separate and short |
| **Tracing** | Prompt version, tool calls, arguments, results, errors, latency and final answer |

## 7. Evaluation

About 40 requests with known correct behaviour, written before prompts are tuned. Targets are initial estimates.

| Property | Check | Target |
|---|---|---|
| Request understood | Typed request matches the expected one | 90% |
| Tool and arguments | Calls match the expected ones | 90% |
| Numerical grounding | Every number appears in a tool result | 100% |
| Attribution | The cited passage or record supports the claim | 90% |
| Refusal | Declines when the evidence is missing | 90% |
| Error handling | Clear message, no invented result | 100% |
| Policy | No budget or permission rule broken | 100% |
| Latency | Median and 95th percentile | Set on day 8 |

**Swap test.** The same typed request and seed are sent through the agent and through a plain API client. The scientific results must be identical.

## 8. Model selection

On day 8, two or three open models that fit in 24 GB are compared on the same 20 requests: valid calls, correct arguments, speed and memory. The smallest adequate model is chosen. The comparison is repeated while training jobs are running, since both share the machine.

## 9. Open questions

- How the site layout is described: zones and landmarks.
- Whether the agent may start an investigation or only propose one.
- Which public documents to include.
