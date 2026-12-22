"""Gas solver: how a leak spreads over a 2D grid.

Grid layout: c[b, y, x] is the gas in one cell, for leak b of a batch.
Words: a border is the line between two cells; an edge is the end of the grid.
Gas outside the grid is clean air (0). Gas that crosses an edge is lost.
"""

import math

import torch
import torch.nn.functional as F


def _net_inflow(flux_x: torch.Tensor, flux_y: torch.Tensor, dx: float) -> torch.Tensor:
    """In minus out for every cell, from the fluxes on its four sides.

    Args:
        flux_x: Flux across each left-right border or edge, shape (B, H, W+1), + = right.
        flux_y: Flux across each top-bottom border or edge, shape (B, H+1, W), + = down.
        dx: Cell width (cells are square).

    Returns:
        Change in each cell per unit time, shape (B, H, W).
    """
    from_left_right = flux_x[:, :, :-1] - flux_x[:, :, 1:]
    from_top_bottom = flux_y[:, :-1, :] - flux_y[:, 1:, :]
    return (from_left_right + from_top_bottom) / dx


def _border_value(
    upup: torch.Tensor, up: torch.Tensor, down: torch.Tensor, C: torch.Tensor
) -> torch.Tensor:
    """Limited (van Leer) guess of the gas carried across a border in one step.

    Args:
        upup: Gas two cells upwind of the border.
        up: Gas in the cell the wind comes from.
        down: Gas in the cell the wind goes to.
        C: Share of a cell the wind crosses in one step, |u| dt / dx.

    Returns:
        Average gas in the slice that crosses, same shape as up.
    """
    a, b = up - upup, down - up
    trend = a * b > 0  # False at a peak or dip: no correction, plain upwind
    safe_sum = torch.where(trend, a + b, torch.ones_like(a))  # avoids 0/0, keeps gradients finite
    correction = torch.where(trend, a * b / safe_sum, torch.zeros_like(a))
    return up + (1 - C) * correction


def diffusion_rate(c: torch.Tensor, D: float, dx: float) -> torch.Tensor:
    """Mixing term D∇²c, worked out as gas crossing borders and edges.

    Args:
        c: Gas in each cell, shape (B, H, W).
        D: How fast gas mixes.
        dx: Cell width (cells are square).

    Returns:
        Change in each cell per unit time from mixing, shape (B, H, W).
    """
    c_pad = F.pad(c, (1, 1, 1, 1))  # zero padding = clean air beyond the edges, (B, H+2, W+2)

    flux_x = -D * (c_pad[:, 1:-1, 1:] - c_pad[:, 1:-1, :-1]) / dx  # (B, H, W+1), + = right
    flux_y = -D * (c_pad[:, 1:, 1:-1] - c_pad[:, :-1, 1:-1]) / dx  # (B, H+1, W), + = down
    return _net_inflow(flux_x, flux_y, dx)


def wind_rate(
    c: torch.Tensor,
    ux: torch.Tensor | float,
    uy: torch.Tensor | float,
    dx: float,
    dt: float,
) -> torch.Tensor:
    """Wind term -u·∇c, worked out as gas carried across borders and edges (limited upwind).

    Args:
        c: Gas in each cell, shape (B, H, W).
        ux: Wind to the right at each left-right border or edge, shape (B, H, W+1), or one number.
        uy: Wind downward at each top-bottom border or edge, shape (B, H+1, W), or one number.
        dx: Cell width (cells are square).
        dt: Time step. The border guess depends on it; at |u| dt / dx = 1 this is plain upwind.

    Returns:
        Change in each cell per unit time from wind, shape (B, H, W).
    """
    ux = torch.as_tensor(ux, dtype=c.dtype, device=c.device)
    uy = torch.as_tensor(uy, dtype=c.dtype, device=c.device)
    c_pad = F.pad(c, (2, 2, 2, 2))  # 2 cells of clean air: the guess looks two cells upwind

    rows = c_pad[:, 2:-2, :]  # (B, H, W+4)
    l2, l1, r1, r2 = rows[..., :-3], rows[..., 1:-2], rows[..., 2:-1], rows[..., 3:]  # (B, H, W+1)
    cols = c_pad[:, :, 2:-2]  # (B, H+4, W)
    t2, t1, b1, b2 = cols[:, :-3], cols[:, 1:-2], cols[:, 2:-1], cols[:, 3:]  # (B, H+1, W)

    Cx, Cy = ux.abs() * dt / dx, uy.abs() * dt / dx
    from_left, from_right = _border_value(l2, l1, r1, Cx), _border_value(r2, r1, l1, Cx)
    from_top, from_bottom = _border_value(t2, t1, b1, Cy), _border_value(b2, b1, t1, Cy)

    flux_x = ux.clamp(min=0) * from_left + ux.clamp(max=0) * from_right  # upwind picks a side
    flux_y = uy.clamp(min=0) * from_top + uy.clamp(max=0) * from_bottom
    return _net_inflow(flux_x, flux_y, dx)


def safe_dt(
    ux: torch.Tensor | float,
    uy: torch.Tensor | float,
    D: float,
    dx: float,
    fraction: float = 0.8,
) -> float:
    """Time step: a fraction of the tightest of the three one-pass limits.

    Args:
        ux: Wind to the right on the borders, shape (B, H, W+1), or one number.
        uy: Wind downward on the borders, shape (B, H+1, W), or one number.
        D: How fast gas mixes.
        dx: Cell width (cells are square).
        fraction: Share of the limit to use; 0.8 agreed on day 1.

    Returns:
        The time step.
    """
    speed_x = torch.as_tensor(ux).abs().max().item()
    speed_y = torch.as_tensor(uy).abs().max().item()
    limits = [
        dx / speed_x if speed_x > 0 else math.inf,  # wind left-right: C <= 1
        dx / speed_y if speed_y > 0 else math.inf,  # wind up-down
        dx**2 / (4 * D) if D > 0 else math.inf,  # mixing: a cell gives away at most all it has
    ]
    if min(limits) == math.inf:
        raise ValueError("no wind and no mixing: nothing sets a time step")
    return fraction * min(limits)


def share_weights(
    x: torch.Tensor, y: torch.Tensor, shape: tuple[int, int], dx: float
) -> torch.Tensor:
    """Each point's share of each cell: its 4 nearest cell centres, by closeness. Sums to 1.

    Args:
        x: Position to the right, shape (B,). Cell centre i is at (i + 0.5) dx.
        y: Position downward, shape (B,).
        shape: Grid size (H, W).
        dx: Cell width (cells are square).

    Returns:
        Weights, shape (B, H, W), zero outside the 4 cells.
    """
    H, W = shape
    fx = (x / dx - 0.5).clamp(0, W - 1)  # cells from the first centre; clamped, nothing off-grid
    fy = (y / dx - 0.5).clamp(0, H - 1)
    i0 = fx.floor().clamp(max=W - 2).long()  # left cell; at the last centre, use the last pair
    j0 = fy.floor().clamp(max=H - 2).long()  # top cell
    tx, ty = fx - i0, fy - j0  # closeness to the right / lower cell, 0 to 1
    b = torch.arange(x.shape[0])
    weights = torch.zeros(x.shape[0], H, W, dtype=fx.dtype)
    shares = [
        (0, 0, (1 - tx) * (1 - ty)),  # top-left
        (0, 1, tx * (1 - ty)),  # top-right
        (1, 0, (1 - tx) * ty),  # bottom-left
        (1, 1, tx * ty),  # bottom-right
    ]
    for dj, di, w in shares:
        weights = weights.index_put((b, j0 + dj, i0 + di), w, accumulate=True)
    return weights


def leak_source(
    x: torch.Tensor,
    y: torch.Tensor,
    strength: torch.Tensor | float,
    shape: tuple[int, int],
    dx: float,
) -> torch.Tensor:
    """How fast each leak adds gas to each cell, shared over its 4 nearest cell centres.

    Args:
        x: Leak position to the right, shape (B,).
        y: Leak position downward, shape (B,).
        strength: Gas the leak adds per second, shape (B,) or one number.
        shape: Grid size (H, W).
        dx: Cell width (cells are square).

    Returns:
        Source rate S, shape (B, H, W), with S.sum() * dx**2 == strength.
    """
    weights = share_weights(x, y, shape, dx)
    q = torch.as_tensor(strength, dtype=weights.dtype).reshape(-1, 1, 1) / dx**2  # per area
    return q * weights


def read_at(c: torch.Tensor, x: torch.Tensor, y: torch.Tensor, dx: float) -> torch.Tensor:
    """Gas at a point, blended from its 4 nearest cells: the leak's sharing run backwards.

    Args:
        c: Gas in each cell, shape (B, H, W).
        x: Point position to the right, shape (B,).
        y: Point position downward, shape (B,).
        dx: Cell width (cells are square).

    Returns:
        Gas at each point, shape (B,).
    """
    return (share_weights(x, y, c.shape[1:], dx) * c).sum(dim=(1, 2))


def step(
    c: torch.Tensor,
    ux: torch.Tensor | float,
    uy: torch.Tensor | float,
    D: float,
    dx: float,
    dt: float,
    x_first: bool = True,
    source: torch.Tensor | None = None,
) -> torch.Tensor:
    """One time step in three passes: wind left-right, wind up-down, then mixing.

    Each pass is forward Euler. Doing the wind one direction at a time keeps gas from going
    negative in diagonal wind (journal page 07).

    Args:
        c: Gas in each cell, shape (B, H, W).
        ux: Wind to the right on the borders, shape (B, H, W+1), or one number.
        uy: Wind downward on the borders, shape (B, H+1, W), or one number.
        D: How fast gas mixes.
        dx: Cell width (cells are square).
        dt: Time step, at most safe_dt(...).
        x_first: Do the left-right pass first; False does up-down first.
        source: Gas added per second per area, shape (B, H, W), e.g. from leak_source.

    Returns:
        Gas after the step, shape (B, H, W).
    """
    passes = [(ux, 0.0), (0.0, uy)] if x_first else [(0.0, uy), (ux, 0.0)]
    for pass_ux, pass_uy in passes:
        c = c + dt * wind_rate(c, pass_ux, pass_uy, dx, dt)
    rate = diffusion_rate(c, D, dx)
    if source is not None:
        rate = rate + source
    return c + dt * rate


def run(
    c: torch.Tensor,
    ux: torch.Tensor | float,
    uy: torch.Tensor | float,
    D: float,
    dx: float,
    t_end: float,
    source: torch.Tensor | None = None,
) -> torch.Tensor:
    """Step the gas forward from time 0 to t_end.

    Args:
        c: Gas at time 0, shape (B, H, W).
        ux: Wind to the right on the borders, shape (B, H, W+1), or one number.
        uy: Wind downward on the borders, shape (B, H+1, W), or one number.
        D: How fast gas mixes.
        dx: Cell width (cells are square).
        t_end: Time to stop.
        source: Gas added per second per area, shape (B, H, W), held steady over the run.

    Returns:
        Gas at t_end, shape (B, H, W).
    """
    n_steps = math.ceil(t_end / safe_dt(ux, uy, D, dx))
    dt = t_end / n_steps  # a little under the safe step, so the last step lands on t_end
    for k in range(n_steps):
        x_first = k % 2 == 0  # swap the order so neither goes first
        c = step(c, ux, uy, D, dx, dt, x_first=x_first, source=source)
    return c
