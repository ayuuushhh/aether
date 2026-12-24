# 07 · Solver part 3: time stepping

Day 2, Tuesday 22 December 2026. Updated as we go.

## The rule from lesson 1

One step: $\text{new} = \text{old} + \Delta t \times \text{rate now}$ (forward Euler). Safe only if a cell gives away no more gas than it holds in one step:

```math
\LARGE
\Delta t \;\le\; \frac{1}{r}, \qquad r \;=\; \frac{|u_x| + |u_y|}{\Delta x} + \frac{4D}{\Delta x^2}
```

With $u = 0.5$, $D = 0.004$, $\Delta x = 1/64$: about $0.0103$. Agreed on day 1: use 80% of it.

## Check with the real solver (limited wind), 22 December

Sharp block of gas, 64 × 64, run to $t = 1$. "Limit" is the rule above.

| Wind | Mixing $D$ | 80% | 100% | 110% |
|---|---|---|---|---|
| right, 0.5 | 0.004 | fine | fine | blows up |
| diagonal, 0.35 + 0.35 | 0.004 | fine | fine | blows up |
| right, 0.5 | 0 | fine | fine | blows up |
| diagonal, 0.35 + 0.35 | 0 | **negative gas (−0.40)** | negative (−3.0) | blows up |

Diagonal wind with no mixing needs 50% of the limit to stay at or above zero (60%: −0.0003).

Moving the wind in two passes, first left–right, then up–down, each using only its own wind: no negative gas even at 100% of the one-direction limit ($\Delta x / \lvert u \rvert$), and the block's peak stays at 0.998 (unsplit at 50%: 0.945). Total gas the same in every run.

Day 1's guess that the limited correction halves the safe step ($0.0077$) was about right, but only for diagonal wind without mixing.

**Limits:** one block shape, one grid, $t = 1$, steady wind.

## Design call: two passes

![Two passes stop a cell being overdrawn](figures/33-two-passes.svg)

Chosen by Ayush. One step: wind left–right, then wind up–down, then mixing, each $\text{new} = \text{old} + \Delta t \times \text{rate}$. The step is 80% of the tightest of three limits:

```math
\LARGE
\Delta t \;=\; 0.8\, \min \{ \Delta t_x,\; \Delta t_y,\; \Delta t_D \}
```

```math
\LARGE
\Delta t_x = \frac{\Delta x}{\max |u_x|}, \quad \Delta t_y = \frac{\Delta x}{\max |u_y|}, \quad \Delta t_D = \frac{\Delta x^2}{4D}
```

With $u = 0.5$ right, $D = 0.004$, $\Delta x = 1/64$: wind $0.0313$, mixing $0.0153$, so mixing sets it: $\Delta t = 0.0122$.

## The code

Three functions in `src/aether/solver.py`:

```python
dt = 0.8 * min(dx / speed_x, dx / speed_y, dx**2 / (4 * D))   # safe_dt; a missing wind or D sets no limit

c = c + dt * wind_rate(c, ux, 0.0, dx, dt)                    # step, pass 1: left-right (swaps
c = c + dt * wind_rate(c, 0.0, uy, dx, dt)                    # pass 2: up-down       each step)
c = c + dt * diffusion_rate(c, D, dx)                         # pass 3: mixing

n_steps = ceil(t_end / safe_dt(...)); dt = t_end / n_steps    # run: lands exactly on t_end
```

## Tests (written first)

1. **Safe step by hand:** $u = 0.5$, $D = 0.004$, $\Delta x = 1/64$ → $0.0122$ (mixing sets it); no mixing, $u_y = -1$ → $0.0125$.
2. **Never negative:** the case that broke, diagonal wind, no mixing, $t = 1$.
3. **Total kept** over many steps, gas far from the edges.
4. **Exact blob:** a round blob of gas slides by $u t$ and its squared width grows by $2Dt$. Our error at $t = 0.5$: **0.73%** wind right, **0.95%** diagonal (upwind alone read 23.5% low on day 1). Test limit 2%.

Break check: swapping in one-pass stepping fails tests 2 and 4.

## 80% or 100% of the safe step?

Promised on day 1. Same blob, $t = 0.5$:

| Wind | 80% | 100% |
|---|---|---|
| right | 41 steps, 0.73% error | 33 steps, 0.72% |
| diagonal | 41 steps, 0.95% | 33 steps, 0.94% |

Accuracy is the same; 100% saves 20% of the steps (about 2 ms here). But 110% blew up, so 100% has no margin. Keep 80%: when the wind changes over time, a step worked out from the wind at the start could otherwise tip over the edge.

**To do when wind varies in time:** `run` works out `dt` once, from the wind it is given. Varying wind will need `dt` from the strongest wind over the whole run, or worked out again each step.

## Does going first matter? (Ayush's question)

Diagonal blob, $t = 0.5$, left–right first vs up–down first:

- **Same wind everywhere:** the two orders differ by $3.6 \times 10^{-10}$ of the gas, nothing. Like walking 3 east then 4 north, or 4 north then 3 east: same place.
- **Wind that changes across the site** (stronger towards the bottom): they differ by **0.56%** of the gas. After the first move the gas sits somewhere else, so the second move gets a different wind.

Standard fix: swap the order every step (left–right first, then up–down first, and so on), so neither direction is always first.

**Done (chosen by Ayush):** `step(..., x_first)` and `run` swaps it every step. Test: wind that is a mirror image across the diagonal, on a blob that is too, so the right answer is mirror-symmetric. Lopsidedness: always left–right first **0.817%**, swapped **0.020%**.

## Predictions

| Question | Ayush's guess | What happened | Why |
|---|---|---|---|
