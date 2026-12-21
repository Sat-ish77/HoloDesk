"""
What changed on the screen, found on the laptop for free. A paid look at an
unchanged screen is never needed, and a small change needs only a small picture.
"""

from __future__ import annotations

import numpy as np

TILE, DIFFERENT, ENOUGH = 40, 28, 8


def changed(before, now) -> tuple[int, int, int, int] | None:
    """The box around everything that changed between two pictures of one size, or
    None. The clock's corner does not count. A different size is all new."""
    if before is None or before.size != now.size:
        return 0, 0, now.width, now.height
    a, b = (np.asarray(i.convert("L"), dtype=np.int16) for i in (before, now))
    diff = np.abs(a - b) > DIFFERENT
    h, w = diff.shape
    diff[int(h * 0.94):, int(w * 0.8):] = False
    rows, cols = -(-h // TILE), -(-w // TILE)
    full = np.zeros((rows * TILE, cols * TILE), dtype=bool)
    full[:h, :w] = diff
    ys, xs = np.nonzero(full.reshape(rows, TILE, cols, TILE).sum(axis=(1, 3)) >= ENOUGH)
    if not len(ys):
        return None
    return int(xs.min() * TILE), int(ys.min() * TILE), int(min(w, (xs.max() + 1) * TILE)), int(min(h, (ys.max() + 1) * TILE))


def part(box: tuple[int, int, int, int], size: tuple[int, int], margin: int = 40) -> tuple[int, int, int, int] | None:
    """The changed part with a little around it, or None when most of the screen changed."""
    x0, y0, x1, y1 = max(0, box[0] - margin), max(0, box[1] - margin), min(size[0], box[2] + margin), min(size[1], box[3] + margin)
    return (x0, y0, x1, y1) if (x1 - x0) * (y1 - y0) < 0.4 * size[0] * size[1] else None
