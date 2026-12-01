"""Fig. 2A (p. 5): the upper edge of the gray 99.95% confidence band around the MAP estimate.

Axes as in fig2a_eq2 (find_axes; x ticks 0-200, y ticks 0.000-0.015 um^2).
In each requested column, the non-white ink (gray < 235: the gray band and the black lines drawn on it)
is split into runs, bridging gaps of up to 3 px; the band is the run holding the most light-gray
(150-235) pixels. Its top row is the upper edge. Where that edge pixel is black
ink (a line drawn over the band edge) the true edge may lie under the line, so the interval is widened
by the line's thickness on the side it could hide.
"""
import math

import numpy as np
from scipy import ndimage
from boxgraph.digitize import Axis, find_axes

EDGE = "hi"
X_LABELS = [0, 50, 100, 150, 200]
Y_LABELS = [0.0, 0.005, 0.010, 0.015]


def _axes(image):
    f = find_axes(image)
    if len(f.x_ticks) != len(X_LABELS) or len(f.y_ticks) != len(Y_LABELS):
        raise ValueError(f"tick count {len(f.x_ticks)}, {len(f.y_ticks)}")
    xa = Axis("linear", list(zip(sorted(f.x_ticks), X_LABELS)))
    ya = Axis("linear", list(zip(sorted(f.y_ticks, reverse=True), Y_LABELS)))
    return f, xa, ya


def _spans(col, gap=3):
    idx = np.nonzero(col)[0]
    if idx.size == 0:
        return []
    cuts = np.nonzero(np.diff(idx) > gap + 1)[0]
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return list(zip(starts.tolist(), ends.tolist()))


def read(image, at):
    f, xa, ya = _axes(image)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    gray = image.astype(float).mean(axis=2)
    inside = np.zeros_like(gray, bool)
    inside[int(f.box[1]) + 2:int(f.x_axis_row - 25), int(f.y_axis_col + 25):] = True
    ink = (gray < 235) & inside
    dark = ndimage.binary_erosion((gray < 100) & inside, structure=np.ones((7, 7), bool))
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        # the solid line: the thick dark run whose band of rows also holds dark pixels 40 columns away
        rows = np.nonzero(dark[:, col])[0]
        spans = _spans(ink[:, col])
        if rows.size == 0 or not spans:
            out.append({"x": float(x), "y": None, "note": "no band found"})
            continue
        light = (gray[:, col] > 150) & (gray[:, col] < 235)       # the band's own gray
        sp = max(spans, key=lambda s: int(light[s[0]:s[1] + 1].sum()))
        edge = sp[0] if EDGE == "hi" else sp[1] + 1
        lo_px, hi_px = edge - 2.0 - my, edge + 2.0 + my   # 2 px: antialiased edge and slope across the x misfit
        note = f"band rows {sp[0]}-{sp[1]}"
        probe = sp[0] + 2 if EDGE == "hi" else sp[1] - 2
        if gray[probe, col] < 100:
            # a black line is drawn on the edge: the band may end anywhere under it
            k = probe
            step = 1 if EDGE == "hi" else -1
            while 0 <= k < gray.shape[0] and gray[k, col] < 100:
                k += step
            if EDGE == "hi":
                hi_px = max(hi_px, k + my)
            else:
                lo_px = min(lo_px, k - my)
            note += "; edge under a black line, interval widened by its thickness"
        a, b = ya.to_value(hi_px), ya.to_value(lo_px)
        out.append({"x": float(x), "y": ya.to_value(edge), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, float(edge)], "px_lo": lo_px, "px_hi": hi_px, "note": note})
    return out
