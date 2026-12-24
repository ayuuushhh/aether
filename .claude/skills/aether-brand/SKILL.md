---
name: aether-brand
description: Make or change anything AETHER shows to outsiders so it matches the brand - README text and pictures, engineering documents (architecture, product, evaluation, agent design), diagrams, charts, the web page, demo slides, social images. Use it whenever Ayush asks for a picture, chart, diagram, banner, page, copy or wording for the README or product ("polish the README", "make a diagram of", "add a chart", "reword this", "design the page"), even if the word brand is not used. Not for journal pages or lessons.
---

# AETHER brand

`docs/BRAND.md` holds every rule. Read it first, every time. This is the procedure.

1. **Look** at the current README pictures in `docs/assets/` before adding one. Match them. A new diagram ends in `diagram()`, which adds the key.
2. **Check what is built.** `docs/PROGRESS.md` decides what may be shown as built (solid) and what is planned (dashed, or the word "planned").
3. **Draw with code.** Import from `scripts/brand.py`. Never type a hex code, font name or new marker in a `make_*.py` file; if the kit lacks something, add it to the kit and to `docs/BRAND.md`.
4. **Write the copy** in the technical voice from `docs/BRAND.md`. Design documents also follow its "Engineering documents" section. Numbers come from a notebook or a test.
5. **Redraw:** `python scripts/make_all.py`.
6. **Test:** `pytest` (all of it: `test_brand.py`, `test_docs.py` and `test_consistency.py` hold the standards).
7. **Look at the result** in light and dark at README width (about 840 px). Check for labels on top of lines, text touching a box, and anything that could be removed.
8. **Show Ayush** both modes before committing.

When Ayush corrects the look or wording, fix it, then add the rule to `docs/BRAND.md` so it is not needed twice.

When a build is finished, update the README with it: its box in `make_architecture.py`, the diagrams it changes in `make_blueprints.py`, its status in `docs/PRODUCT.md`, its card in `make_product.py`, the roadmap, and the results chart if there is a new number.
