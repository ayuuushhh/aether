---
name: aether-teach
description: Teach one AETHER concept and build it. Covers the problem, a picture, the maths, how each maths line becomes a code line (with tensor shapes), the architecture and why it is built that way, and "the ropes": how real companies build that piece as a system (platform, services, data, infra, AI engineering). Claude writes the code; Ayush decides and explains. Use it whenever Ayush starts or continues a concept or build ("teach me X", "next concept", "lesson 2", "let's build the solver", "how does the Bayes update work in our code", "carry on with the forecaster"), even if he doesn't name the skill. For session start and end, use aether-session instead.
---

# AETHER teach

Ayush wants to become an engineer who can design systems, not someone who types syntax. So each lesson teaches four things: the **concept**, how the **maths becomes code**, the **architecture**, and **the ropes**: how real systems are built around code like ours, which Python alone never shows. Ayush directs (brief, design choice, review, ship) and Claude writes all the code; the loop is in `CLAUDE.md`, "How we build". Ayush must be able to explain any core line and find it in the code.

## How to talk

Lesson 1 showed what gets in the way, so:

- **Plain thing first, then the term.** Say "the gas value in the sensor's cell, plus noise" before calling it "a reading". Never use a word for something you haven't shown.
- **Picture first.** Use the inline visual tool, one idea per drawing, with the code's own names and shapes.
- **Worked numbers**, not symbols alone: `[10, 4, 2]`, `u = 0.5` → `+3`.
- **One idea per reply.** Few words, simple English. Ayush will ask for more.
- **Challenge.** If a choice is weak, even one already agreed, say so and say what you'd do instead.

## The lesson

Run these phases in order. Skip a phase only when Ayush shows he already knows it.

1. **Problem.** What are we trying to do, and what breaks without this idea? Tie it to the product (finding a leak with few readings).
2. **Picture.** Draw the mechanism with worked numbers.
3. **Maths.** The objective or equation, with each symbol named in our problem's words.
4. **Maths ↔ code.** Before the code, show the map: each maths term next to the code line that computes it, with shapes. For example:

   | Maths | Code | Shape |
   |---|---|---|
   | $\partial c / \partial t$ | `rate = adv + diff + src` | `(B, 64, 64)` |
   | $𝐮 \cdot \nabla c$ (upwind) | `flux = u * c_up` | `(B, 64, 65)` |

   Also say which way gradients flow, when they matter.
5. **Architecture.** Where this piece sits in the system, its inputs and outputs (its interface), what could replace it later, and how it scales (batch size, memory, device, run time). Name the industry-standard approach and one alternative, with when each wins.
6. **Known answer.** No check questions or quizzes (decided 2026-12-22). If Ayush offers a guess, write it in the concept's journal page (table below) at once. For core algorithms and interfaces, turn the known answer into a test now (for example `assert abs(total - 2.0) < 1e-10`), and run it to see it fail.
7. **Brief and build.** Ayush gives a brief of about 5 lines (what, limits, how we will know it works); Claude sharpens it, and design choices still open get 2 or 3 options with costs. Then Claude builds the whole piece, running it as it goes. Models and services get tests after; every bug fixed gets a test.
8. **Test and compare.** Check against something known (an exact answer, a conserved total, a tiny hand example), then against the baseline on the shared held-out scenarios. Record it in a notebook straight away (rules in `CLAUDE.md`, "Experiments"). Fill in the prediction table: what happened, and why.
9. **Review and ship.** Claude brings the evidence, then the few core lines next to their maths, then what could break and what was not tested. Ayush questions it and accepts it or sends it back. Never quiz. End with something that runs (a command, an API or a page). Ayush explains it back only when he chooses to (status 4 needs it). Then the rope (below).

## The ropes

One per concept: take the piece we just built and show how a real company would build it as part of a system. Python shows the algorithm; the rope shows everything around it.

- **Real version.** Where it runs (laptop, GPU, cluster, drone), how it is deployed, scaled and watched, and how it fails.
- **Tools teams use**, named plainly, with what each one does. No tool lists without the job it does.
- **AETHER's gap.** What we would change to get there, and what we skip on purpose in two weeks.
- **A picture**: our piece in the middle, the real system around it.
- Pick from `references/ropes.md` (by build), or from a real moment in the session.
- Update `docs/ARCHITECTURE.md`: the diagrams it changes (`scripts/make_blueprints.py`), the component table, interfaces, failure modes, and its row in "Path to production". Follow "Engineering documents" in `docs/BRAND.md`.
- Log it in `docs/journal/00-ropes.md`: one line, plus a link to the concept page.

Teach it; don't build infrastructure for it unless the plan already has it (B7 serving, B8 MCP and tracing). Installing anything needs Ayush's OK.

## Claude Code skills

Ayush wants to get good at directing Claude Code. Teach one feature when the work calls for it, with our own repo as the example: a brief that worked against one that didn't, plan mode, `CLAUDE.md`, skills, hooks, subagents, reviewing a diff. Say in one line why it helps here. No tours of features we don't need.

## Records

- **Where we stopped.** When a lesson pauses, write in `docs/PROGRESS.md` under Now: `In lesson: <concept>, phase <N>`. On resume, read it and continue from there.
- **Decisions** go in the PROGRESS Decisions table with the date, as they happen.
- **Prediction table**, on the concept's journal page (`docs/journal/NN-name.md`):

  ```markdown
  ## Predictions
  | Question | Ayush's guess | What happened | Why |
  |---|---|---|---|
  ```

- **Curriculum status** (`docs/CURRICULUM.md`) rises only with evidence: `1` after phases 1 to 5, `2` when code exists and tests pass, `3` after the baseline comparison is recorded, `4` only after Ayush explains it, finds it in the code and names its limits.
- **End of concept** (after phase 9): write or finish the concept's journal page. Redraw the chat diagrams as SVGs in `docs/journal/figures/` (copy the style from an existing figure, check with `xmllint --noout`). Add the ropes line. No authorship credits on the page; the README covers that. Maths follows "Maths" in `docs/BRAND.md`, with symbols from `docs/GLOSSARY.md`; run `pytest tests/test_docs.py`. Never touch "Ayush's notes".

## Hard rules from the project

- The LLM never solves the PDE, invents uncertainty or picks measurements.
- Hidden ground truth never reaches models or agents; keep it in separate storage.
- Baseline first. A new model replaces the old one only by passing the same held-out tests behind the same interface.
- Seed everything with 42 via `aether.seed`; derive extra seeds from it. Split by scenario. Record failures and costs.
- If a build passes its planned hours, say so and suggest what to shrink.
