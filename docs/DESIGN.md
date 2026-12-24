# Design language

Quiet, technical, evidence first. References picked by Ayush: Palantir, PhysicsX, BeyondMath, Anduril, Arondite.

| Name | Colour | Means |
|---|---|---|
| Ink | `#111316` | Text, the main data, anything built |
| Paper | `#FAFAF8` | Background |
| Signal | `#E4501A` | The leak, the target, or the one thing to look at |
| Muted | `#6B7078` | Labels |
| Grey | `#9AA0A6` | Context and comparisons |
| Rule | `#E1E3E6` | Hairlines |

Dark mode: background `#0B0D10`, ink `#E8EAED`, signal `#FF6A2B`.

- **Orange is rare.** If two things in a picture are orange, ask whether both need to be. One exception in plots: imagined gas is an orange map, so it can't be mistaken for the real gas in ink.
- **Gas is ink, orange is the accent.** In README pictures ink is the physical world: gas, the true source, the route so far. The orange gradient follows AETHER from evidence to decision: readings that detected gas, likely sources, the estimate, the next measurement. Nothing else gets it, apart from the short bar under the wordmark and above each status. If orange covers most of a picture, it is wrong.
- **One marker for a located point:** the thin crosshair (`crosshair` in `scripts/make_hero.py`), always the same size. Ink for the true source; orange for the estimate and the next measurement. A distance or limit is a thin dashed circle, never a marker. Thin lines, no filled blobs. If the detail is too small to read, bracket the area and magnify it beside the map.
- **Never by colour alone.** Add a label or a different marker too.
- **Type:** Inter or Helvetica Neue for words, a monospace font for small labels and numbers.
- **Shape:** flat, square, thin lines, lots of space. No emoji, shadows or decorative gradients (the banner's small bar is the only one).
- **No decoration:** no numbered tags above titles, no label that repeats the title. If removing it loses nothing, remove it.
- **README pictures carry no small grey captions.** Name a marker beside it, in ink, large enough to read; the rest goes in the README text under the picture. Hidden truth is still labelled in its panel title.
- **Words:** say what was measured and its limit. No sales talk. Name parts by their function ("Source inference"), not with a slogan ("It works backwards to the leak"). Plain, declarative sentences.

**In code:** `from aether.style import use_style`, then `use_style()` before plotting. Gas and trust maps use `INK_MAP`, imagined gas uses `SIGNAL_MAP`. README pictures come from the `scripts/make_*.py` files; in the architecture picture, solid means built and dashed means planned.
