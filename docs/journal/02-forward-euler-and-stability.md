# 02 · Forward Euler and blow-up

Lesson 1, Monday 21 December 2026. B1 groundwork.

**One line:** cut space into cells, then step every cell forward in time with $\text{new} = \text{old} + \Delta t \times \text{rate now}$. Too big a step and it blows up.

## PDE → many ODEs

![PDE to ODEs to forward Euler](figures/08-pde-to-odes.svg)

Once space is cut into cells, slopes and bends become subtractions between neighbours. Each cell gets its own ODE (method of lines):

```math
\LARGE
\frac{d c_i}{d t} \;=\; -\,u\, \frac{c_i - c_{i-1}}{\Delta x} \;+\; D\, \frac{c_{i-1} - 2 c_i + c_{i+1}}{\Delta x^2} \;+\; S_i
```

64 × 64 grid = 4,096 linked ODEs.

## Cell width: the fixed gap between cells

![Delta x](figures/09-delta-x.svg)

Slope = rise ÷ run. Our site is 1 wide with 64 cells, so $\Delta x = 1/64$. Mixing divides by $\Delta x^2$ because it is a slope of a slope.

## The step

```math
\LARGE
c^{\,n+1} \;=\; c^{\,n} \;+\; \Delta t\, ( -\, 𝐮 \cdot \nabla c^{\,n} + D\, \nabla^2 c^{\,n} + S )
```

$n$ is the step number, not a power. Our cell: $4 + 0.1 \times (3 + 0.4 + 0) = 4.34$.

```python
c = c + dt * (wind + mixing + S)  # every array (B, 64, 64)
```

## It is integration, with rectangles

![Euler as area under the rate curve](figures/10-euler-area.svg)

Leak cell $dc/dt = 2 - 0.5c$, from empty: exact $1.57$; one step $2.00$; two half steps $1.75$. Smaller steps, thinner rectangles, closer answer.

## "Rate now"

![Rate checked at the start of each step](figures/11-rate-now.svg)

Euler checks the rate from the gas it has now, walks straight for one step, then checks again. Between checks it misses that the rate is falling, so it overshoots.

## Blow-up, one cell

![Step size: settle or blow up](figures/12-step-size-one-cell.svg)

Each step multiplies the distance from the right answer by $1 - 0.5 \Delta t$. It must not grow, so $\Delta t < 2 / 0.5 = 4$.

## Blow-up, our real grid

![Share of gas a cell gives away per step](figures/13-solver-blow-up.svg)

**Rule: a cell can't give away more gas than it has in one step.**

```math
\LARGE
\Delta t \;\le\; \frac{1}{r}, \qquad r \;=\; \frac{u}{\Delta x} + \frac{4D}{\Delta x^2}
```

Here $r$ is the share of its gas a cell gives away per unit time. On our grid $r = 32 + 65.5 = 97.5$, so $\Delta t \le 0.0103$.

Throwaway test, 64 × 64, leak strength 1, plain upwind (not in the repo):

| $\Delta t$ | Result |
|---|---|
| 0.005 | settled, max 63.8 |
| 0.010 | settled, max 63.8 |
| 0.0105 | negative gas, down to about −132 |
| 0.011 | over 1 billion after 177 steps |
| 0.015 | over 1 billion after 34 steps |

In the grid the limit is half the single-cell one, because neighbours swing the opposite way and double the push.

---

- **Problem:** there is no neat formula for 4,096 linked cells with changing wind, so we add up small steps.
- **Limits:** not blowing up ≠ accurate. We still check against an exact answer on day 2.
- **Alternatives:** other ODE steppers (e.g. RK4) fit in the same place; forward Euler is the simplest.
- **Cost to remember:** halve $\Delta x$ and the mixing limit gets 4× smaller, on 4× more cells.
- **Interview line (draft):** "Explicit Euler on a grid is only stable if each cell gives away less than all its gas per step, so the time step is tied to wind speed and cell size."
