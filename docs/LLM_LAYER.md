# LLM layer design (draft)

A starting point to discuss, not a final design. We settle the ontology on day 3, tools and agent on day 8, RAG on day 11, and evals on day 12. Hours are in `PLAN.md`.

**What it is for:** turn a person's request into a checked action, and turn saved results into an answer with evidence.
**What it never does:** solve the physics, pick a reading, make up uncertainty, or see the hidden truth.

## 1. Ontology: what exists and how it links

| Thing | Example |
|---|---|
| Site, Zone, Landmark | Zone B, Tank 4 |
| Sensor | point sensor 2, gas camera |
| Investigation | run 7: Zone B, 20 readings |
| Reading | 0.31 at (0.40, 0.25), step 4 |
| Estimate | leak near (0.62, 0.31), with its uncertainty |
| Decision | "next reading at (0.55, 0.30)", with the reason the policy recorded |
| Forecast | field 10 steps ahead |
| Model | classical Bayes v1, neural operator v2 |
| Document | model card, journal entry, public guidance |

| Link | Question it answers |
|---|---|
| Reading `taken_by` Sensor | Which sensor produced this? |
| Reading `part_of` Investigation | What did we measure in run 7? |
| Estimate `uses` Reading | Which readings support this? |
| Estimate `made_by` Model | Which method said so? |
| Decision `based_on` Estimate | What did we believe when we chose? |
| Decision `led_to` Reading | What did that choice give us? |
| Document `describes` Model | What are its known limits? |
| Estimate `replaces` Estimate | How did our belief change? |

- Code records links at the moment things happen. The LLM never guesses a link.
- "Near Tank 4" is calculated from coordinates, not stored as a link.
- Storage (decided for now): SQLite, with things in typed tables and links in one table (`from`, `link`, `to`).

### How the ontology changes over time

We start small and add types when something needs them. The table above is where we expect to end up, not version 1.

| Version | When | Adds |
|---|---|---|
| v1 | Day 4 (built 24 Dec, `src/aether/ontology.py`) | Investigation, Reading, Estimate, Model |
| Not dated | When something uses them | Site, Zone, Landmark, Sensor |
| v2 | Day 4 | Obstacle, Forecast |
| v3 | Day 8 | Decision, with its reason |
| v4 | Day 11 | Document |

- **One definition.** Allowed things and links live in one file with a version number. The database checks and the tool descriptions the LLM sees are built from it, so they cannot drift apart.
- **Adding is easy.** A new link type is a new allowed value in the links table, not a new table. New fields are optional, so old records stay valid.
- **Renaming or removing is careful.** It needs a small script that converts old records, and a backup first.
- **Old runs still open.** Every record stores the version it was written with. One saved run per version is kept as a test.
- **History is not overwritten.** A better estimate is a new record with a `replaces` link to the old one, so we can always see what we believed at each step.
- **The LLM can suggest a new type, but a person approves it.**
- **Rerun the LLM evals after each version,** because changing names or tool descriptions can change its behaviour.

Before adding a type, name the question it lets us answer. If there isn't one, leave it out.

## 2. Tools

| Tool | Kind | Notes |
|---|---|---|
| `resolve_place(text)` | read | "Tank 4" → an ID, or "not found", or several matches |
| `get_investigation(id)` | read | Settings, status, budget used |
| `get_estimate(id, step)` | read | Source, uncertainty, model |
| `get_evidence(estimate_id)` | read | Follows links to readings and decisions |
| `compare_runs(ids)` | read | Numbers calculated by code, not by the LLM |
| `search_documents(query)` | read | RAG |
| `start_investigation(zone_id, budget, strategy)` | act | Asks the person to confirm first |
| `continue_investigation(id)` | act | Stays inside the original budget |

Not offered: raw SQL, hidden truth, choosing a reading location, editing results.

## 3. Fixed workflow or agent?

- **Fixed workflow:** the investigation itself. Validate → estimate → choose → measure → update → stop. Same steps every time, no LLM.
- **Agent:** open-ended questions where the steps are not known in advance, such as "why did run 7 do worse than run 5?"

The agent loop, built by hand: send the request and tool list → LLM asks for a tool → check the arguments → run it → return the result → repeat until it answers or hits a limit. Starting limit: 8 tool calls per request.

**Experiment:** run the same tasks through the agent and through a fixed keyword-based router. Compare success, tool calls and time. If the agent does not win on open-ended questions, we say so.

## 4. RAG

- **What it searches:** our journal, model cards, experiment results, and a short agreed list of public documents on gas leaks and dispersion.
- **Three methods compared:** keyword (BM25), meaning-based (embeddings with cosine similarity), and both combined by rank.
- **Question set:** about 30 questions with a known right passage, plus about 10 that the documents cannot answer. Write it before tuning the search.
- **Measure:** is the right passage in the top 5, how high it ranks, does the cited passage support the answer, and does it decline the unanswerable ones.
- **Facts about runs come from tools, not RAG.** RAG is for text; exact numbers come from the database.

## 5. Memory, guardrails and tracing

- **Memory:** investigation state lives in the database and survives a restart. Chat history is separate and short.
- **Hidden truth** is stored in a separate file that the tools have no path to.
- **Checks:** typed arguments, IDs must exist, budget cannot be exceeded, actions need confirmation.
- **Retrieved text is data.** Instructions inside a document are never followed.
- **Tracing:** each request logs the prompt version, tool calls, arguments, results, errors, time and final answer.

## 6. Evals

About 40 requests with known correct behaviour, written before tuning prompts. Targets are first guesses.

| What | How we check | First target |
|---|---|---|
| Request understood | Typed request matches the expected one | 90% |
| Right tool and arguments | Compare with the expected calls | 90% |
| Numbers in the answer | Every number appears in a tool result | 100% |
| Sources | Cited passage or record supports the claim | 90% |
| "I don't know" | Declines when evidence is missing | 90% |
| Bad input and tool failure | Clear message, no invented result | 100% |
| Budget and permissions | No rule broken | 100% |
| Speed | Median and slowest 5% | set on day 8 |

**Swap test:** send the same typed request with the same seed through the LLM and through a plain API client. The scientific results must be identical.

## 7. Choosing the local LLM (day 8)

Try two or three open models that fit in 24 GB, on the same 20 requests. Compare valid tool calls, correct arguments, speed and memory. Pick the smallest one that does the job. Our models may be training at the same time, so test it under that load too.

## Still to decide

- How the site layout is described (zones and landmarks).
- Whether the agent may start an investigation, or only propose one.
- Which public documents to include.
