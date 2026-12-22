"""Gas solver: how a leak spreads over a 2D grid.

Grid layout: c[b, y, x] is the gas in one cell, for leak b of a batch.
Words: a border is the line between two cells; an edge is the end of the grid.
Gas outside the grid is clean air (0). Gas that crosses an edge is lost.
"""

import torch
import torch.nn.functional as F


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

    rate_x = (flux_x[:, :, :-1] - flux_x[:, :, 1:]) / dx  # in - out
    rate_y = (flux_y[:, :-1, :] - flux_y[:, 1:, :]) / dx
    return rate_x + rate_y
