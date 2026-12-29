"""What keeps its light at night."""


def bright(cols):
    """Which of these linear colours are lamps, lit windows and neon, which keep their light at night."""
    high, low = cols.max(-1), cols.min(-1)
    return ((cols[..., 0] > 0.84) & (cols[..., 1] > 0.3) & (cols[..., 2] < 0.3)) | ((high > 0.78) & (low < 0.07) & (cols.sum(-1) > 1.2))
