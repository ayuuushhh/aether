"""Gas solver: how a leak spreads over a 2D grid.

Grid layout: c[b, y, x] is the gas in one cell, for leak b of a batch.
Words: a border is the line between two cells; an edge is the end of the grid.
Gas outside the grid is clean air (0). Gas that crosses an edge is lost.
"""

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
