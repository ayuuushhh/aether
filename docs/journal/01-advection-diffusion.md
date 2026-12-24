# 01 · Advection–diffusion: how gas moves

Lesson 1, Monday 21 December 2026. B1 groundwork, not a numbered curriculum concept.

**One line:** the leak adds gas, the wind carries it, mixing spreads it out.

![Gas plume from one leak](figures/01-plume.svg)

After 1 s with $u = 0.5$, $D = 0.004$: the wind moves the gas $u \cdot t = 0.5$; mixing spreads it only $\sqrt{2Dt} \approx 0.09$.

## The equation

```math
\LARGE
\frac{\partial c}{\partial t} \;=\; -\, 𝐮 \cdot \nabla c \;+\; D\, \nabla^2 c \;+\; S
```

![The equation in plain words](figures/07-equation-parts.svg)

**Change in gas here = what the wind brings + what mixing evens out + what the leak adds.**

| Symbol | Say | Simple meaning |
|---|---|---|
| $c$ | c | how much gas is at this spot |
| $\partial c / \partial t$ | dee c by dee t | how fast the gas **at this spot** goes up or down |
| $𝐮$ | u | wind velocity: speed and direction, e.g. $(0.5, 0)$ = right at 0.5 |
| $\nabla c$ | grad c | arrow pointing to more gas |
| $\cdot$ | dot | multiply matching directions, then add |
| $D$ | D | how strongly gas spreads: small = thin plume |
| $\nabla^2 c$ | del squared c | do my neighbours have more gas than me? |
| $S$ | source | gas the leak adds; zero everywhere else |

## It is bookkeeping for one cell

![Gas budget for one cell](figures/02-cell-budget.svg)

Row $[10, 4, 2]$, wind $0.5$, $D = 0.1$: wind $5 - 2 = +3$, mixing $0.6 - 0.2 = +0.4$, leak $0$. Total $+3.4$ per second.

## Wind cares about slope, mixing cares about bend

![Slope versus bend](figures/03-slope-vs-bend.svg)

## The gradient: arrow to more gas

![Grad c as an arrow](figures/04-grad-c.svg)

- One step right: $+3$. One step up: $+4$. So $\nabla c = (3, 4)$, length 5.
- $𝐮 \cdot \nabla c$: wind $(0.5, 0)$ gives $0.5 \times 3 + 0 \times 4 = 1.5$. The minus makes it $-1.5$: wind brings cleaner air from the left, so the level falls.

## The Laplacian: compare me with my neighbours

![Del squared c](figures/05-laplacian.svg)

```math
\LARGE
\nabla^2 c \;=\; c_{\text{up}} + c_{\text{down}} + c_{\text{left}} + c_{\text{right}} - 4\, c
```

This is for cell width 1.
"Squared" = slope of the slope: in $[10, 4, 2]$ the slopes are $-6$ then $-2$, a change of $+4$.

## The source: the tap

![The leak adds gas, wind moves it](figures/06-leak-source.svg)

- Only $S$ makes new gas, so the total rises by exactly 2 each second. **This is a check for our solver.**
- The leak cell settles at 4, where the wind removes $0.5 \times 4 = 2$, the same as the leak adds.
- $S$ is three numbers: position $x, y$ and strength $q$. Finding them is the whole point of AETHER.

## What we solve for

![Forward and backward](figures/25-forward-backward.svg)

---

- **Problem:** we need "leak + wind → gas everywhere" before we can work backwards from readings to the leak.
- **Where it fits:** the simulator (pretend site) and the leak finder's guess-checking both use it.
- **Limits:** 2D only; no height, gas weight or reactions; assumes the wind does not squash the air.
- **Still open:** the slider prediction. Double the wind, same leak: does a downwind sensor read higher, lower or the same once settled?
- **Interview line (draft):** "Gas concentration changes because wind carries it, turbulence spreads it and the leak adds it. Each grid cell just balances what comes in and goes out."
