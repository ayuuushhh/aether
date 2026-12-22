# 06 · Solver part 2: wind (advection)

Day 2, Tuesday 22 December 2026. Code: `src/aether/solver.py` (`wind_rate`), tests: `tests/test_solver.py`. Drafted by Claude from our chat; rewrite in your own words. Updated as we go.

## The rule

Wind carries gas across each border: **flux = wind speed × gas in the cell the wind comes from** (upwind).

$$F_{j,\,i+\frac12} = \begin{cases} u \, c_{j,\,i} & u > 0 \text{ (wind right: take from the left cell)} \\ u \, c_{j,\,i+1} & u < 0 \text{ (wind left: take from the right cell)} \end{cases}$$

Then the same bookkeeping as mixing: change = in − out,

$$R_{j,i} = \frac{F_{j,\,i-\frac12} - F_{j,\,i+\frac12}}{\Delta x}$$

Row `[10, 4, 2]`, `u = 0.5`, `dx = 1`: fluxes `0, 5, 2, 1`, changes `−5, +3, +1`. The `+3` is lesson 1's wind part.

- The sign of the flux carries the direction: `u = −0.5` across the border between 10 and 4 gives `−0.5 × 4 = −2`, 2 units moving left. (Ayush's quick check: right.)
- The clean-air padding handles both edges: wind blowing in brings `0`, wind blowing out carries gas away.

## Design call: wind lives on the borders (staggered grid)

Chosen by Ayush. `ux` has shape `(B, H, W+1)`, one value per left–right border or edge; `uy` has `(B, H+1, W)`. A single number also works (broadcasting).

- The flux needs `u` at the border, so no averaging step.
- Varying wind later (the headline experiment) needs no rewrite.
- Standard in weather, ocean and fluid codes ("Arakawa C-grid", "MAC grid").
- Wind measured at points or cell centres is averaged onto borders once, outside the solver.

## The code

Written by Claude (Ayush asked for it), reviewed together. The interview rep stays open.

```python
ux = torch.as_tensor(ux, dtype=c.dtype, device=c.device)  # a plain number becomes a tensor
c_pad = F.pad(c, (1, 1, 1, 1))  # clean air beyond the edges
left, right = c_pad[:, 1:-1, :-1], c_pad[:, 1:-1, 1:]  # either side of each x border, (B, H, W+1)
flux_x = ux.clamp(min=0) * left + ux.clamp(max=0) * right  # upwind
rate_x = (flux_x[:, :, :-1] - flux_x[:, :, 1:]) / dx  # in - out
```

The flux line is the upwind rule written without an `if`:

$$F_{j,\,i+\frac12} = u^{+}\,c_{j,\,i} + u^{-}\,c_{j,\,i+1}, \qquad u^{+} = \max(u, 0), \;\; u^{-} = \min(u, 0)$$

Wind right: $u^- = 0$, only the left cell counts. Wind left: $u^+ = 0$, only the right cell counts.

## Is there a diagonal flux?

No. Gas only crosses the four sides of a cell. Diagonal wind is split into `ux` and `uy`, so gas reaches the diagonal cell by two side steps (right, then down), not one corner step.

- It ends up in the right place on average, but spreads more than real wind would. That is the 23.5% diagonal shortfall from lesson 1; wind along the grid read 0.0% low.
- Mixing has the same four-sides-only pattern; its error is small and shrinks quickly with smaller cells.
- Fixes: the limited correction (planned, 1.9% low on diagonal wind in lesson 1's check), or corner transport upwind, which adds the corner amounts directly (LeVeque, from memory). Try the second only if the exact-plume test with diagonal wind still reads clearly low.

## Code review (done together)

Most important first: (1) the padding and in − out lines were copied from mixing, so in − out moved into a shared `_net_inflow(flux_x, flux_y, dx)`; each term now only computes its fluxes. (2) Upwind smears gas (the 23.5% diagonal shortfall); the limited correction is next. (3) The safe time step `Δt ≤ Δx/|u|` is enforced by the time-step function, not here. (4) The Mac GPU has no float64: exact checks on the CPU, fast runs in float32. (5) Inflow edges bring clean air: fine for one leak on open ground. (6) Editor formatter wraps at 88, `pyproject.toml` says 100.

Rope: sort review findings by severity (must fix, should fix, note, nit) and approve once the must-fixes are done.

## Tests (written first)

1. **Wind right:** `[10, 4, 2]`, `u = 0.5` → `[−5, +3, +1]`.
2. **Wind left:** `u = −0.5` → `[−3, −1, −1]`.
3. **Wind down:** same column, `uy = 0.5` → `[−5, +3, +1]`.
4. **Total kept:** random wind on every border, gas away from the edges → total change `0`.

## Predictions

| Question | Ayush's guess | What happened | Why |
|---|---|---|---|
| If the flux used the average of the two cells (central) instead of upwind, which tests fail? | Tests 1–3 fail, test 4 passes (after a hint) | **Right.** With central swapped in, tests 1–3 failed and test 4 passed | Central gives different border values (`3.5` not `5`), but still one shared flux per border, so the total is kept. Keeping the total ≠ being right |
