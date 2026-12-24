# 08 · Solver part 4: the leak

Day 2, Tuesday 22 December 2026.

## The problem

A leak is a point, but the solver stores one number per cell. Putting it all in the nearest cell makes readings jump in steps as the leak moves: moving it a little changes nothing, so the leak finder sees a flat slope. Sharing it over the 4 nearest cell centres makes readings change smoothly (decided 21 December).

![Leak shared over four cells](figures/34-leak-shares.svg)

## The maths

Leak at $(x, y)$, strength $q$ (gas per second). With $t_x$, $t_y$ = how close it is to the right and lower centre (0 to 1):

```math
\LARGE
S_k \;=\; \frac{q\, w_k}{\Delta x^2}, \qquad \sum_{k=1}^{4} w_k \;=\; 1
```

| Cell | Share $w_k$ |
|---|---|
| Upper left | $(1 - t_x)(1 - t_y)$ |
| Upper right | $t_x (1 - t_y)$ |
| Lower left | $(1 - t_x) t_y$ |
| Lower right | $t_x t_y$ |

Divide by $\Delta x^2$ because $c$ is gas per area: the total is `c.sum() * dx**2`. The shares add to 1, so the leak adds $q$ per second wherever it sits.

| Maths | Code | Shape |
|---|---|---|
| position in cells from the first centre | `fx = x / dx - 0.5` | `(B,)` |
| closeness across, $t_x$ | `tx = fx - i0` | `(B,)` |
| 4 shares, $w_k$ | `shares = [(0, 0, (1-tx)*(1-ty)), ...]` | `(B,)` each |
| $S_k = q w_k / \Delta x^2$ | `S.index_put((b, j0+dj, i0+di), q*w, accumulate=True)` | `(B, H, W)` |
| $\partial c / \partial t$ gains $S$ | `rate = diffusion_rate(...) + source` | `(B, H, W)` |

## Design calls (defaults, open to change)

- **The solver never sees leak positions.** `leak_source(x, y, strength, shape, dx)` builds `S` once; `step` and `run` take `source=None`. Two leaks are two fields added; the leak finder builds many guesses without touching the solver.
- **A leak within half a cell of an edge is clamped** to the outer centres, so no gas lands off the grid. The slope is zero there; scenarios keep leaks inside anyway.
- The leak is added in the mixing pass: $c + \Delta t (\text{mixing} + S)$.

## Tests (written first, then seen to fail)

| Test | Result |
|---|---|
| Hand example: shares 0.28 / 0.12 / 0.42 / 0.18 | pass |
| Shares add to the strength at 8 random spots, edges included | pass, to $10^{-12}$ |
| Strength 1 for 2 s, one step, no wind or mixing, adds 2 | error 0.0 |
| `run` with wind and mixing for 2 s adds 2 | error $9 \times 10^{-16}$, never negative |
| A downwind reading has a slope with leak position | slope 25.1 (reading 0.678) |

Mutation check: swapping `tx` and `ty` in one share broke 4 of the 5 leak tests.

## Interview lines (draft)

- "A point source on a grid is spread over the nearest cells with bilinear weights, so the field is a smooth function of source position. That keeps gradients useful for inversion."
- "Shares sum to one, so the injected mass is exact: I test strength × time to machine precision."

## Predictions

| Question | Ayush's guess | What happened | Why |
|---|---|---|---|
| | | | |
