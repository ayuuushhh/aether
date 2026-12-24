# AETHER brand guide

How AETHER looks and sounds, written so the next picture or page matches the last one. References picked by Ayush: Palantir, PhysicsX, BeyondMath, Anduril, Arondite.

**In one line:** quiet, technical and confident. The evidence does the selling.

## Colour

| Name | Light | Dark | Means |
|---|---|---|---|
| Ink | `#111316` | `#E8EAED` | Text, gas, the physical world, anything built |
| Background | `#FAFAF8` | `#0B0D10` | Paper in light, near-black in dark |
| Signal | `#E4501A` | `#FF6A2B` | What AETHER concludes: the estimate, the next measurement, the target |
| Muted | `#6B7078` | `#7D838C` | Planned parts, guides |
| Rule | `#E1E3E6` | `#262A30` | Frames and gridlines |

- **Orange is rare.** It follows AETHER from evidence to decision, and marks a target line on a chart. If it covers most of a picture, it is wrong.
- **Gas is ink.** In notebooks only, imagined gas is an orange map, so it can't be mistaken for real gas.
- **Never by colour alone.** Add a label, a dash or a different marker.
- **The gradient** (red to amber) appears in three places: the bar under the wordmark, the bar above each status, and the line to the next measurement.

## Type

- Inter, then Helvetica Neue, Helvetica, Arial. One family for everything in a picture.
- Pictures are 1280 wide. Panel titles 20 to 23, body 17 to 19, never below 15. GitHub shrinks them by about a third.
- Wordmark: `ΛETHER`, wide spacing. The Λ is a drawn shape, exactly as wide as the bar below it.

## Shape and marks

- Flat, square, thin lines, generous space. No shadows, rounded cards, icons or emoji.
- **Gas** is a dot matrix: a bigger, stronger dot means more gas.
- **A located point** is the thin crosshair. Ink for the true source, orange for the estimate and the next measurement.
- **The sight**, `sight()` in the kit, is the same crosshair opened up to frame a cloud of likely sources. Orange, for the next measurement only. It never covers the cloud.
- **A measuring point** is a small open orange circle, `sampled()` in the kit. Circles and grid cells in one picture always show the same readings.
- **A distance or limit** is a thin dashed circle or line.
- **Solid outline** means built. **Dashed** means planned.
- **A tinted area** is a boundary: a process, a machine or a trust domain. Its name sits top left.
- **Arrows** point the way data flows. In sequence diagrams, grey arrows are returns.
- **Every diagram ends with a key,** drawn by `diagram()` in the kit. It lists only the marks that diagram uses, always in the same words.
- **C4 diagrams** (context, components, deployment) give each box its type in square brackets under the name: `[Component: Python module]`.
- **Database diagrams** use crow's foot marks for "exactly one", "one or more" and "zero or one".
- **A part has one name** in every diagram, the same as in the code: `finder.py`, not "BayesFinder" in one and "Inference" in another.
- **Charts:** both axes labelled, with units. Show separate runs as faint dots behind the average. State the sample size in the text beside the chart.
- **Nothing decorative.** No numbered tags, no small grey captions, no label that repeats a title. If removing it loses nothing, remove it.
- Hidden truth is always labelled as such.

## Voice

Write like the abstract and methods of a technical paper: precise terms, full sentences, evidence. Never like an advert. The reader is an engineer or researcher. (The journal stays in plain English.)

Use the field's own words: inverse problem, forward model, posterior, credible interval, coverage, calibration, sample efficiency, localise. Give a term its meaning in the same sentence when a reader could mistake it, and never use one that overstates what was done.

| Instead of | Write |
|---|---|
| Ask in plain English and get an answer | The Aether agent is a natural-language interface to the solver and inference engine |
| Find the source. Know how sure you are. | Gas leak localisation from sparse sensor readings |
| **More evidence, better answers.** | **Localisation.** |
| It is solved as bookkeeping on cell borders | The flux leaving one cell enters its neighbour, so transport conserves mass exactly in the interior |
| This is unresolved. A negative result is a valid outcome | Open research question |

- **No slogans.** Headings and bold labels name the subject. No paired punchy sentences, no commands to the reader.
- **Lead with what it does,** in the present tense, with short sentences and active verbs.
- **Say what it yields, then how.** A capability is named for what the user gets (guided search), and its text opens with the result in plain words, then names the method (sequential Bayesian experimental design). Say "leak" for what AETHER finds; "source" is the term in the maths.
- **Mark what isn't built.** Present tense is fine for a planned feature only when "planned" or "in development" sits beside it.
- **Every claim has a number, and every number has a source** in a notebook or a test. The README capabilities picture is the one exception: its figures are in Methods and Results.
- **Say the limits once, plainly.** Simulation only, not tested on real gas. No apology, no burying.
- **British spelling** everywhere: localise, colour, neighbour.
- **Never write:** revolutionary, cutting-edge, seamless, unlock, AI-powered, game-changing.
- The journal keeps its own voice: plain teaching notes. The maths rules below apply to it all the same.

## Engineering documents

These rules cover `ARCHITECTURE.md`, `PRODUCT.md`, `EVALUATION.md`, `LLM_LAYER.md` and any later design document.

1. **Status block** first: scope, status, related documents. Say what is agreed, draft, built and planned.
2. **Numbered sections,** general to specific, so a review can cite "Section 6".
3. **A diagram for anything with structure.** A table is for attributes, never for how parts connect.
4. **Numbered captions** (**Figure 3.**) that say what to notice, not only what it is.
5. **Every claim is checkable:** name the test, notebook or function. Say so when a check does not exist.
6. **Requirements** have an ID, a way to verify them and an honest status.
7. **Decisions** name the alternative and the consequence.
8. **Limits, failure modes and debt** get their own sections.

| To show | Use |
|---|---|
| Who and what the system talks to | C4 context diagram |
| Modules and what each may see | C4 component diagram with trust boundaries |
| One request over time | Sequence diagram |
| Stored records | Entity-relationship diagram |
| Data through an algorithm | Data flow with tensor shapes |
| Steps with a decision | Flowchart |
| Where it runs | Deployment diagram |

## Maths

Show the equation where it earns trust, on its own line in a `math` block, never squeezed into a sentence. Say in words what it does. It must match the code; name the function.

GitHub hands equations to the reader's browser, and Chrome on a Mac has no maths font for tall brackets. So:

- Use a fenced `math` block for display and single dollar signs inline. Never double dollar signs, and never Unicode maths in code ticks: code ticks are for code.
- One symbol per quantity, from the notation table in [`GLOSSARY.md`](GLOSSARY.md#notation). Define each symbol where it first appears.
- Inline, avoid a backslash before punctuation (`\,` `\;` `\{`): GitHub strips the backslash. Write `\lvert u \rvert`, not `|u|`, inside tables.
- Start each `math` block with `\LARGE`.
- Avoid `\left(` and `\right)` around fractions: give the fraction its own symbol and its own line instead.
- Type bold letters directly (𝐱, 𝐮); GitHub drops `\mathbf`.
- Look at the pushed page. A local preview can look better than GitHub does.

## Making pictures

Pictures are drawn by code and never edited by hand, so the same code and data always give the same picture.

**One file holds both light and dark.** `save()` in the kit puts both drawings in one SVG, and the page around it decides which shows. Place it with a plain `<img>`, never `<picture>`: on GitHub that can follow the computer's setting, so a light page on a dark Mac got dark pictures.

| File | Draws |
|---|---|
| `scripts/brand.py` | The kit: colours, fonts, crosshair, arrows, frames. The only place in `scripts/` with a hex code |
| `scripts/make_banner.py` | Wordmark and plume |
| `scripts/make_hero.py` | Truth, readings, reconstruction |
| `scripts/make_product.py` | The three capabilities |
| `scripts/make_architecture.py` | Parts and what flows between them |
| `scripts/make_blueprints.py` | Engineering diagrams for `docs/` |
| `scripts/make_results.py` | Results charts, read from `notebooks/results/` |

```bash
python scripts/make_all.py    # redraw everything
pytest tests/test_brand.py    # colours, fonts, sizes, and no picture out of date
pytest tests/test_docs.py     # maths style, links and pictures in every document
pytest tests/test_consistency.py    # code style, spelling, structure, names and quoted results
```

Plots in notebooks: `from aether.style import use_style`, then `use_style()`.
