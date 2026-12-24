# 03 · Solver design

Agreed Monday 21 December 2026; decisions also in `docs/PROGRESS.md`. Code comes on day 2.

![Solver loop](figures/14-solver-loop.svg)

## Choice 1: count gas crossing each border

![A border between two cells](figures/15-cell-border.svg)

A border is the imaginary line between two cells. Gas passes freely; we count how much crosses each second.

![Two cells: choice 1 and choice 2](figures/16-two-buckets.svg)

- **Choice 1:** what leaves one cell arrives in the next. No gas lost or made by mistake.
- **Choice 2:** how much crosses: wind times the gas level at the border, $F = u c_{\text{border}}$.

## Choice 2: gas level at the border → **limited**

![Three guesses for the border level](figures/17-border-guesses.svg)

We only store each cell's average, so the border level is a guess:

| Method | Border | Rule |
|---|---|---|
| Upwind | 10 | use the cell the wind comes from |
| Central | 7 | average of the two cells |
| **Limited** | **8.5** | upwind, nudged along the trend; no nudge at a peak or dip |

Limited (van Leer), where $c_{\text{up}}$ is the cell the wind comes from:

```math
\LARGE
c_{\text{border}} \;=\; c_{\text{up}} \;+\; \frac{a\, b}{a + b}
```

Here $a = 10 - 12 = -2$ and $b = 4 - 10 = -6$, so the border level is $10 - 1.5 = 8.5$. The correction is zero if $a$ and $b$ have opposite signs.

Throwaway test, reading about 0.4 downwind vs the exact answer (not in the repo):

| Method | Wind along grid | Wind diagonal |
|---|---|---|
| Upwind | 0.0% | **−23.5%** |
| Central | +0.5% | −0.2% |
| Limited | +0.1% | −1.9% |

Upwind adds fake spreading when wind is diagonal. Central can go negative in strong wind. We build upwind first, then add the correction.

## Choice 3: time step → 80% of the limit

Worked out from the strongest wind. Rule of thumb; compare 80% vs 100% on day 2. Limited makes the wind part count double: about $0.0077$ instead of $0.010$.

## Choice 4: share the leak between its 4 nearest cells

![Leak shared between 4 cells](figures/18-leak-sharing.svg)

$0.7 \times 0.6 = 0.42$, or 42%, and so on; shares add to 100%.

```python
i = int(x / dx - 0.5)  # left cell
fx = x / dx - 0.5 - i  # how far across, 0 to 1
```

![Steps versus smooth reading](figures/19-sharing-steps-vs-smooth.svg)

All-in-one-cell gives flat steps: no hint which way to move a guess. Sharing gives a smooth reading, which the day 3 gradients need.

## Choice 5: PyTorch, many leaks at once

![Many leaks stacked](figures/20-many-leaks-batch.svg)

$c$ is `(B, 64, 64)`: one layer per leak. Same code for 1 or 1,000 leaks. PyTorch gives gradients on day 3. Use double precision for exact-answer checks.

## Edges and checks

- Clean air blows in; gas that blows out is gone.
- Gas inside + gas that left = gas released.
- Matches the exact answer for steady wind, straight and diagonal.
- Never negative. Smaller cells → smaller error.

---

- **Interview line (draft):** "A finite-volume solver with a van Leer limiter: it conserves gas exactly and avoids the fake spreading that plain upwind adds when wind is diagonal."
