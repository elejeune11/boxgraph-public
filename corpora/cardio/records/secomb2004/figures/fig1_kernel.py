# Fig. 1 (p. 4): r0 F(s) against s/r0, two black curves.
# This file reads the centerline-source curve (reading fig1_centerline);
# fig1_ring.py is the same code reading the circumference-source curve.
CURVE = "centerline"
# Calibration: the axis lines are the longest dark column (left) and row (bottom);
# tick marks are the short dark runs just outside them, matched in order to the
# printed labels 0.0..0.6 (y) and -6..6 step 2 (x); a least-squares line is fitted
# to each axis and its misfit reported.
# Reading: in the column at x, the dark runs inside the plot box are listed from the
# bottom; the lowest is the ring-source ("circumference") curve and the next one up
# is the centerline curve (the labels and arrows lie above both curves at the
# x positions read, which are on the left half, s/r0 < 0, away from the right arrow).
import numpy as np

Y_LABELS = [0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.0]  # tick rows top to bottom
X_LABELS = [-6, -4, -2, 0, 2, 4, 6]


def _runs(v):
    out, start = [], None
    for i, b in enumerate(v):
        if b and start is None:
            start = i
        elif not b and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(v) - 1))
    return out


def _fit(px, val):
    px, val = np.asarray(px, float), np.asarray(val, float)
    a, b = np.polyfit(px, val, 1)
    mis = float(np.max(np.abs(a * px + b - val)))
    return a, b, mis


def calibrate(dark):
    rows, cols = dark.shape
    col_sum, row_sum = dark.sum(0), dark.sum(1)
    left_cols = [c for c in range(cols // 2) if col_sum[c] > 0.6 * col_sum.max()]
    bottom_rows = [r for r in range(rows // 2, rows) if row_sum[r] > 0.6 * row_sum.max()]
    top_rows = [r for r in range(rows // 2) if row_sum[r] > 0.6 * row_sum.max()]
    x_left, y_bottom = min(left_cols), max(bottom_rows)
    y_top = max(top_rows)
    # y ticks: short marks left of the left axis line
    ystrip = dark[:, x_left - 28:x_left - 2].any(1)
    yt = [(a + b) / 2 for a, b in _runs(ystrip) if b - a < 30]
    yt = [t for t in yt if min(top_rows) - 5 <= t <= y_bottom + 5]
    # x ticks: short marks below the bottom axis line
    xstrip = dark[y_bottom + 4:y_bottom + 30, :].any(0)
    xt = [(a + b) / 2 for a, b in _runs(xstrip) if b - a < 30]
    xt = [t for t in xt if x_left - 15 <= t]
    xt = [t for t in xt if t <= max(c for c in range(cols) if col_sum[c] > 0.6 * col_sum.max()) + 15]
    assert len(yt) == len(Y_LABELS), yt
    assert len(xt) == len(X_LABELS), xt
    ay, by, my = _fit(yt, Y_LABELS)
    ax, bx, mx = _fit(xt, X_LABELS)
    box = (x_left + 14, y_top + 6, max(xt) - 14, y_bottom - 13)
    return (ax, bx, mx), (ay, by, my), box


def read_curve(image, at, which):
    gray = image[..., :3].mean(axis=2)
    dark = gray < 128
    (ax, bx, mx), (ay, by, my), box = calibrate(dark)
    x0, y0, x1, y1 = box
    out = []
    for x in at:
        col = (x - bx) / ax
        c = int(round(col))
        # run list in the column (3 neighbouring columns OR-ed, to bridge gaps)
        strip = dark[y0:y1, c - 1:c + 2].any(1)
        runs = [(a + y0, b + y0) for a, b in _runs(strip)]
        runs.sort(key=lambda r: -r[1])  # from the bottom up
        idx = 0 if which == "circumference" else 1
        if len(runs) <= idx:
            out.append({"x": x, "y": None, "note": "curves merge at this column"})
            continue
        a, b = runs[idx]
        mid = (a + b) / 2
        y = ay * mid + by
        # interval: the run's extent (line thickness, longer where the line is steep)
        # plus the calibration misfit in y and the x misfit times the local slope
        top_v, bot_v = ay * a + by, ay * b + by
        slope_px = 0.0
        stripL = dark[y0:y1, c - 6:c - 3].any(1)
        stripR = dark[y0:y1, c + 4:c + 7].any(1)
        try:
            rl = sorted([(p + y0, q + y0) for p, q in _runs(stripL)], key=lambda r: -r[1])[idx]
            rr = sorted([(p + y0, q + y0) for p, q in _runs(stripR)], key=lambda r: -r[1])[idx]
            slope_px = abs(((rr[0] + rr[1]) - (rl[0] + rl[1])) / 2) / 10.0  # rows per column
        except IndexError:
            pass
        dy_xmis = slope_px * (mx / abs(ax)) * abs(ay)
        half = abs(top_v - bot_v) / 2 + my + dy_xmis
        out.append({
            "x": x, "y": float(y), "lo": float(y - half), "hi": float(y + half),
            "px": [float(col), float(mid)],
            "note": f"run rows {a}-{b}; misfit y {my:.4f}, x {mx:.4f}",
        })
    return out


def read(image, at):
    return read_curve(image, at, CURVE)
