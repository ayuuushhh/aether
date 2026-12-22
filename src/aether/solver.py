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
) -> torch.Tensor:
    """Wind term -u·∇c, worked out as gas carried across borders and edges (upwind).

    Args:
        c: Gas in each cell, shape (B, H, W).
        ux: Wind to the right at each left-right border or edge, shape (B, H, W+1), or one number.
        uy: Wind downward at each top-bottom border or edge, shape (B, H+1, W), or one number.
        dx: Cell width (cells are square).

    Returns:
        Change in each cell per unit time from wind, shape (B, H, W).
    """
    ux = torch.as_tensor(ux, dtype=c.dtype, device=c.device)
    uy = torch.as_tensor(uy, dtype=c.dtype, device=c.device)
    c_pad = F.pad(c, (1, 1, 1, 1))  # zero padding = clean air beyond the edges

    left, right = c_pad[:, 1:-1, :-1], c_pad[:, 1:-1, 1:]  # beside each x border, (B, H, W+1)
    up, down = c_pad[:, :-1, 1:-1], c_pad[:, 1:, 1:-1]  # beside each y border, (B, H+1, W)

    flux_x = ux.clamp(min=0) * left + ux.clamp(max=0) * right  # upwind: from where wind comes
    flux_y = uy.clamp(min=0) * up + uy.clamp(max=0) * down
    return _net_inflow(flux_x, flux_y, dx)
