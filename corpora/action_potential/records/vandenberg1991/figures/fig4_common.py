"""Fig. 4 (p. 9): number of openings per record, one panel per voltage.

Each integer n has a hatched bar (data) left of its x tick and an open bar (predicted)
right of it, sharing the edge at the tick. y ticks 0.0 to 0.6 in steps of 0.1.
Bar widths are measured on the tall bars (columns dark from the baseline up over most
of the bar height); each bar's height is the centre of its top edge line.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("hist_common", os.path.join(os.path.dirname(__file__), "hist_common.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)


def _upward_run(m, col, start):
    n = 0
    r = start
    while r >= 0 and m[r, col]:
        n += 1
        r -= 1
    return n


def read_panel(image, side):
    m = h.dark_mask(image, 190)  # the open bars' edges are thin and grey in the scan
    H, W = m.shape
    c0, c1 = h.y_axis_col(m, 0.3)
    r0, r1 = h.baseline_row(m, c1 + 5)
    thick = r1 - r0 + 1
    yt = h.y_ticks(m, c0, 0, r1 + 3)
    p, ymis, yts, yvs = h.calibrate_y(yt, (r0 + r1) / 2.0, 0.1)
    xt = sorted(h.x_ticks(m, r1, c1 + 20, W - 5))
    sp = float(np.median(np.diff(xt)))
    # x ticks count 0, 1, 2 ... from the first one
    start = r0 - 2
    widths_l, widths_r = [], []
    for t in xt:
        cols = range(int(t - 0.45 * sp), min(int(t + 0.45 * sp), W - 1))
        rl = {c: _upward_run(m, c, start) for c in cols}
        ml = max(n for c, n in rl.items() if c < t - 8)
        mr = max(n for c, n in rl.items() if c > t + 8)
        if ml >= 150:
            widths_l.append(t - min(c for c, n in rl.items() if c < t - 8 and n >= 0.6 * ml))
        if mr >= 150:
            widths_r.append(max(c for c, n in rl.items() if c > t + 8 and n >= 0.6 * mr) - t)
    wl = float(np.median(widths_l)) if widths_l else 0.3 * sp
    wr = float(np.median(widths_r)) if widths_r else 0.3 * sp
    out = []
    for n, t in enumerate(xt):
        if side == "data":
            a, b = int(round(t - wl)), int(round(t))
        else:
            a, b = int(round(t)), int(round(t + wr))
        row, edge, (a, b) = h.bar_top_edges(m, a, b, r0, thick)
        half = thick / 2.0 + 1.0
        if row is None:
            y = 0.0
            top_hi = float(np.polyval(p, r0 - 2 * thick - 4) - np.polyval(p, r0))
            out.append({"x": float(n), "y": y, "lo": 0.0, "hi": top_hi, "px": [(a + b) / 2.0, (r0 + r1) / 2.0],
                        "note": "no bar top separate from the baseline: either no bar, or one no taller than "
                                "two line widths (the interval)"})
            continue
        y = float(np.polyval(p, row))
        dy = abs(p[0]) * half + ymis
        out.append({"x": float(n), "y": y, "lo": max(y - dy, 0.0), "hi": y + dy, "px": [(a + b) / 2.0, row],
                    "note": f"top edge rows {edge[0]}-{edge[1]}; bar columns {a}-{b}; interval half the line "
                            f"thickness plus 1 px plus y calibration misfit {ymis:.4f}"})
    return out
