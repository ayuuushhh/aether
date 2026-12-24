# Curriculum coverage matrix

Every concept in `AETHER_SPEC.md` section 4 has a row. Depth, build and exercise follow the plan agreed on 2026-12-21.

**Depth** (labels from the spec)
- **Core**: built from scratch (no framework), on the main product path. Claude writes the code; Ayush can explain every line.
- **Bounded**: a small, meaningful experiment.
- **Adaptation**: an existing implementation, changed and tested for our problem.
- **Integration**: a library or service is wired in; its internals are not claimed as our work.

**Status** (each needs the one before it)
- `0` Not started
- `1` Taught: problem, maths, shapes and trade-offs covered
- `2` Implemented: code written and tests pass
- `3` Evidenced: compared with a baseline, result recorded
- `4` Complete: Ayush can explain it, find it in the code, defend the result and name its limits

**Written by**: filled in once code exists (`Ayush`, `Claude`, `Together`, `Library`).

## Builds

| Build | What it is | Hours |
|---|---|---|
| B1 | Simulator, inverse solver and first end-to-end service | 12 |
| B2 | Shared encoder | 4 |
| B3 | Fusion, and the hybrid leak finder | 6 |
| B4 | Field generator | 6 |
| B5 | Forecaster, also tested inside the leak search | 9 |
| B6 | Sensing policy, with travel cost | 11 |
| B7 | Shrink and serve | 5 |
| B8 | Operator layer | 18 |
| n/a | Write-up (7) and buffer (4) | 11 |
| | **Total** | **82** |

## The 29 original concepts

| # | Theme | Concept | Build | Depth | Exercise | Written by | Evidence | Status |
|---|---|---|---|---|---|---|---|---|
| 1 | Representation | Embeddings | B2 | Bounded | Encode sensor readings and states; inspect the latent space | | | 0 |
| 2 | Representation | Contrastive learning | B2 | Bounded | InfoNCE on matched and mismatched views of one state | | | 0 |
| 3 | Representation | Self-supervised learning | B2 | Bounded | Masked reconstruction pretraining, against training from scratch | | | 0 |
| 4 | Multimodal | Vision encoders | B2 | Bounded | Small patch encoder on observable camera input only | | | 0 |
| 5 | Multimodal | Cross-attention | B3 | Core | Write attention by hand; field queries attend to sensor tokens | | | 0 |
| 6 | Multimodal | Modality fusion | B3 | Bounded | Fused model against each single modality | | | 0 |
| 7 | Multimodal | VLMs | B3 | Bounded | Miniature image–text alignment with an explicit objective | | | 0 |
| 8 | Multimodal | VLAs | B6 | Bounded | Miniature: image and instruction to a sensing action, against the validated controller | | | 0 |
| 9 | Generative | Diffusion | B4 | Core | Conditional field reconstruction from sparse readings | | | 0 |
| 10 | Generative | Flow matching | B4 | Bounded | Same network and target as diffusion, different objective | | | 0 |
| 11 | Generative | Autoregressive modelling | B5 | Bounded | Step-by-step forecast; error against horizon | | | 0 |
| 12 | Generative | World models | B5 | Bounded | Learned dynamics tested on held-out multi-step rollouts | | | 0 |
| 13 | SciML | PINNs | B1 | Bounded | PDE residual plus boundary terms, against the solver | | | 0 |
| 14 | SciML | Neural operators | B5 | Core | Small Fourier neural operator across varying inputs; then used inside the leak search against a fast solver | | | 0 |
| 15 | SciML | Differentiable simulation | B1 | Core | Backpropagate through the advection–diffusion solver | Claude (solver) | Groundwork only: PyTorch solver built and tested, [05](journal/05-diffusion-solver.md), [06](journal/06-wind-solver.md), [07](journal/07-time-stepping.md); gradients not yet taught or tested | 0 |
| 16 | SciML | Inverse problems | B1 | Core | Bayesian source inference, plus gradient-based recovery; later a hybrid with the learned model | Claude (Bayes finder); Ayush chose the design | Bayes half: [page 10](journal/10-bayesian-leak-finder.md), compared with the highest reading ([01](../notebooks/01-leak-finder.ipynb)) and stress-tested ([02](../notebooks/02-finder-stress-test.ipynb)). Stays at 2 until the gradient half is built | 2 |
| 17 | Decision-making | Reinforcement learning | B6 | Bounded | Minimal policy gradient for sensing, against simple policies | | | 0 |
| 18 | Decision-making | Imitation learning | B6 | Bounded | Behaviour cloning from the uncertainty-guided policy | | | 0 |
| 19 | Decision-making | Action prediction | B6 | Bounded | Action accuracy reported separately from closed-loop results | | | 0 |
| 20 | Efficiency | Quantisation | B7 | Adaptation | Size, latency and error trade-off on one trained model | | | 0 |
| 21 | Efficiency | Knowledge distillation | B7 | Bounded | Student against teacher and an independently trained student | | | 0 |
| 22 | Efficiency | Adaptive sampling | B6 | Core | Uncertainty-guided readings, against random and evenly spread; with and without travel cost | | | 0 |
| 23 | Efficiency | Inference optimisation | B7 | Adaptation | One targeted, measured speed-up against a fixed baseline | | | 0 |
| 24 | Systems | LLMs | B8 | Integration | Request to typed investigation; explanations tied to evidence | | | 0 |
| 25 | Systems | RAG | B8 | Core | Keyword, meaning-based and combined search, compared on a fixed question set; answers with sources | | | 0 |
| 26 | Systems | Agents and tool calling | B8 | Core | Write the tool loop by hand with typed, limited tools; compare with a fixed workflow | | | 0 |
| 27 | Systems | Evaluation | B8 | Core | Shared held-out suite from B1 onwards; agent tests in B8 | | | 0 |
| 28 | Systems | Distributed training | B7 | Bounded | Two-process data parallel with hand-written gradient averaging | | | 0 |
| 29 | Systems | Model serving | B7 | Integration | One trained model behind the stable interface from B1 | | | 0 |

## Expanded AI engineering topics

These are part of B8's 18 hours; `docs/PLAN.md` has the split.

| # | Topic | Depth | Exercise | Written by | Evidence | Status |
|---|---|---|---|---|---|---|
| E1 | Ontology / semantic modelling | Core | Typed entities and relationships, versioned so they can grow without breaking old runs | Claude | [page 11](journal/11-service-and-links.md), `src/aether/ontology.py`, `tests/test_store.py` | 2 |
| E2 | Knowledge graphs | Bounded | Follow links between records to answer "which readings support this estimate?" | Claude | First query only: `Store.evidence`, [page 11](journal/11-service-and-links.md); more on day 10 | 1 |
| E3 | MCP | Integration | Expose the existing typed tools through an MCP server | | | 0 |
| E4 | Deterministic and agentic workflows | Core | Fixed investigation loop; agent only for open-ended requests | | | 0 |
| E5 | Persistent state and memory | Core | Saved, resumable investigations with provenance | | | 0 |
| E6 | Guardrails | Bounded | Schema checks, permissions, budget limits, confirmations | | | 0 |
| E7 | Observability | Integration | Structured traces of runs and tool calls | | | 0 |
| E8 | System-level evals | Core | Tool choice, bad inputs, abstention, and an LLM-swap test | | | 0 |

## Concept records

One page per concept in `docs/journal/`, copied from `docs/journal/TEMPLATE.md`. Link it in the Evidence column. A concept needs its record before it can reach status 4.
