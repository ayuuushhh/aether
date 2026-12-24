# 05 · Solver part 1: mixing (diffusion)

Day 2, Tuesday 22 December 2026. Code: `src/aether/solver.py` (`diffusion_rate`), tests: `tests/test_solver.py`.

## What we are doing

![Where mixing sits in the solver](figures/30-where-mixing-sits.svg)

The solver turns a leak and the wind into a gas map. Each time step adds three things: mixing, wind, leak. This page is **mixing**, the $D\nabla^2 c$ term of the gas equation.

## Flux, the plain version

![Flux between two cells](figures/26-flux-plain.svg)

- Between two cells, some gas crosses the **border** every second. That amount is the **flux**.
- How much: $D (10 - 4) / \Delta x = 0.1 \times 6 = 0.6$. Bigger difference, more crosses.
- Like a bank transfer: written once, taken from one cell, given to the other. Gas can't appear or vanish.

## One arrow per border and edge

![Flux along a row](figures/27-flux-row.svg)

- A **border** is between two cells. An **edge** is the end of the grid (see `docs/GLOSSARY.md`).
- Outside the edges is **clean air** (zero gas), so gas at an edge leaks out and is lost.
- Each arrow points from more gas to less. Gas does cross both ways; the flux is what is left after they cancel.
- A cell's change = in − out: cell 1 gets $0.6 - 0.2 = +0.4$, the same as lesson 1.

## Where the flux hides in the equation

The equation says $D \nabla^2 c$, not "flux". Rewrite it and the flux appears; the two minus signs cancel:

```math
\LARGE
D\, \nabla^2 c \;=\; \nabla \cdot ( D\, \nabla c ) \;=\; -\,\nabla \cdot 𝐅, \qquad 𝐅 \;=\; -D\, \nabla c
```

| Maths | Meaning here | Code | Shape |
|---|---|---|---|
| $\nabla c$ | slope across a border: $(4 - 10)/1 = -6$ | `c_pad[..., 1:] - c_pad[..., :-1]` | `(B, H, W+1)` |
| $𝐅 = -D \nabla c$ (helper, not in the equation) | gas crossing that border: $+0.6$ | `flux_x = -D * slope / dx` | `(B, H, W+1)` |
| $-\nabla \cdot 𝐅$ | in − out for each cell: $+0.4$ | `from_left_right = flux_x[..., :-1] - flux_x[..., 1:]` (in `_net_inflow`) | `(B, H, W)` |

- $\nabla c$ points uphill (to more gas); gas flows downhill, hence the minus in $𝐅 = -D \nabla c$.
- Slopes and fluxes live on borders and edges, so $W$ cells have $W + 1$ of them ($W - 1$ borders + 2 edges). Changes live in cells, back to $W$.

## The code, in three pieces

```python
c_pad = F.pad(c, (1, 1, 1, 1))                                  # 1. clean air ring    (B, H+2, W+2)
flux_x = -D * (c_pad[:, 1:-1, 1:] - c_pad[:, 1:-1, :-1]) / dx   # 2. flux, left-right  (B, H, W+1)
flux_y = -D * (c_pad[:, 1:, 1:-1] - c_pad[:, :-1, 1:-1]) / dx   #    flux, top-bottom  (B, H+1, W)
return _net_inflow(flux_x, flux_y, dx)                          # 3. in − out, shared with wind

# _net_inflow, since day 2 shared by every term:
from_left_right = flux_x[:, :, :-1] - flux_x[:, :, 1:]          #    in from left − out to right
from_top_bottom = flux_y[:, :-1, :] - flux_y[:, 1:, :]          #    in from top − out to bottom
return (from_left_right + from_top_bottom) / dx                 #    (B, H, W)
```

- Shifting the padded grid by one cell and subtracting gives every slope at once, no loop.
- Run on the row $[10, 4, 2]$: `flux_x` is $[-1.0, +0.6, +0.2, +0.2]$, the numbers in the drawing.
- In 2D the middle cell gets $-0.4$, not $+0.4$: sideways $+0.4$, plus $-0.8$ escaping into clean air above and below.
- `0.6000000238` in float32 is rounding, not a bug; the tests use float64.

## Every line as an equation

$i$ counts cells left to right, $j$ top to bottom; code `c[b, y, x]` is $c_{j,i}$. $i + 1/2$ is the border (or edge) between cell $i$ and cell $i+1$.

`c_pad = F.pad(c, (1, 1, 1, 1))`: clean air outside the grid

```math
\LARGE
c_{j,i} = 0 \quad \text{for } i \in \{-1, W\} \text{ or } j \in \{-1, H\}
```

`flux_x = -D * (c_pad[:, 1:-1, 1:] - c_pad[:, 1:-1, :-1]) / dx`: gas crossing each left–right border, $\approx -D \partial c / \partial x$

```math
\LARGE
F_{j,\,i+1/2} \;=\; -D\, \frac{c_{j,\,i+1} - c_{j,\,i}}{\Delta x}
```

`flux_y = -D * (c_pad[:, 1:, 1:-1] - c_pad[:, :-1, 1:-1]) / dx`: same, top–bottom, $\approx -D \partial c / \partial y$

```math
\LARGE
G_{j+1/2,\,i} \;=\; -D\, \frac{c_{j+1,\,i} - c_{j,\,i}}{\Delta x}
```

`from_left_right = flux_x[:, :, :-1] - flux_x[:, :, 1:]`, then `/ dx`: in from left − out to right, $\approx -\partial F/\partial x$

```math
\LARGE
R_{j,i} \;=\; \frac{F_{j,\,i-1/2} - F_{j,\,i+1/2}}{\Delta x}
```

`from_top_bottom = flux_y[:, :-1, :] - flux_y[:, 1:, :]`, then `/ dx`: in from above − out below, $\approx -\partial G/\partial y$

```math
\LARGE
Q_{j,i} \;=\; \frac{G_{j-1/2,\,i} - G_{j+1/2,\,i}}{\Delta x}
```

`return (from_left_right + from_top_bottom) / dx`: total change from mixing, $\approx D\nabla^2 c$

```math
\LARGE
\frac{d c_{j,i}}{d t} \;=\; R_{j,i} + Q_{j,i} \;=\; D\, \frac{N_{j,i} - 4\, c_{j,i}}{\Delta x^2}
```

where $N_{j,i}$ is the sum of the four neighbours:

```math
\LARGE
N_{j,i} \;=\; c_{j,i+1} + c_{j,i-1} + c_{j+1,i} + c_{j-1,i}
```

Slices: `c_pad` is shifted one place, so `c_pad[:, 1:-1, 1:]` is the right neighbour $c_{j,i+1}$ and `c_pad[:, 1:-1, :-1]` is the cell itself $c_{j,i}$. Hand test centre: $0.1 \times (0+0+0+0-4)/1^2 = -0.4$.

## Why the total stays the same

![Borders cancel](figures/28-borders-cancel.svg)

- Every border's flux is subtracted from one cell and added to the next, so it cancels in the total.
- Edges have no partner cell, but if the edge cells hold no gas, the edge flux is $-D (0 - 0) = 0$.
- So the total change is 0 until gas reaches an edge. After that it drops, which is correct.

## The tests (written first, then the code)

![The three tests](figures/29-diffusion-tests.svg)

1. **Hand example:** 1 unit in the centre of 3×3. Sides $+0.1$, centre $-0.4$, corners $0$. Are the numbers right?
2. **Total kept:** random patch in the middle of 64×64. Total change $0$. Does any border make or lose gas?
3. **Edge loss:** gas in a corner. Two edges × $0.1$ → total $-0.2$. Do the edges let gas out?

All three failed first (empty function), then passed.

## Predictions

| Question | Ayush's guess | What happened | Why |
|---|---|---|---|
| If the clean-air padding is forgotten, which of the 3 tests catches it? | Test 3, edge loss | **Right.** Only test 3 failed (padding swapped for copied edges, `mode="replicate"`) | Tests 1 and 2 have no gas touching the edge, so clean air and copied edges look the same to them |

## The rope: mutation testing

Breaking the code on purpose to check the tests notice. Each test catches only the mistakes it was built for, so we need several. Tools such as `mutmut` do this automatically.

## Where Claude's explanation got in the way

- "Flux" was used before showing the thing it names (gas crossing one border per second). Fixed with the bank-transfer drawing.
- "Border" was used for both the line between cells and the end of the grid. Now two words: border and edge.
- A drawing showed arrows that looked two-way; redrawn with one head each.
