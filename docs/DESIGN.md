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

- **Orange is rare.** If two things in a picture are orange, ask whether both need to be. One exception: imagined gas is an orange map, so it can't be mistaken for the real gas in ink.
- **Never by colour alone.** Add a label or a different marker too.
- **Type:** Inter or Helvetica Neue for words, a monospace font for small labels and numbers.
- **Shape:** flat, square, thin lines, lots of space. No emoji, shadows or decorative gradients (the banner's small bar is the only one).
- **No decoration:** no numbered tags above titles, no label that repeats the title. If removing it loses nothing, remove it.
- **Words:** say what was measured and its limit. No sales talk.

**In code:** `from aether.style import use_style`, then `use_style()` before plotting. Gas and trust maps use `INK_MAP`, imagined gas uses `SIGNAL_MAP`. README pictures come from `scripts/make_banner.py` and `scripts/make_hero.py`.
