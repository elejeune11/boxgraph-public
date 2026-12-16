"""Fig. 10 (p. 15): the extended model's rate constants against voltage, straight lines on a
log10 rate axis, three panels.

Calibration from the image: the box is the long dark frame; the long y ticks sticking out to the
left of the y axis (about twice the length of the minor ones) are matched bottom to top to the
printed labels 50 (the bottom frame line), 100, 1000, 1E4 and fitted on log10; the x ticks below the x axis are the labelled ones,
-70 (at the y axis) to -20 in steps of 10. A line is picked by its order from the top among
the dark runs in a column just inside the left (or right) frame edge, then traced across the
panel (boxgraph.digitize.trace, which follows the recent slope through crossings).
"""
import math

import numpy as np

from boxgraph import digitize as dg

Y_LABELS = [50.0, 100.0, 1000.0, 1.0e4]


def frame(m):
    H, W = m.shape
    colrun = [dg._longest_run(m[:, c]) for c in range(W)]
    tall = max(r[0] for r in colrun)
    cols = [c for c in range(W) if colrun[c][0] >= 0.8 * tall]
    left = [c for c in cols if c - cols[0] <= 15]
    right = [c for c in cols if cols[-1] - c <= 15]
    rowrun = [dg._longest_run(m[r, :]) for r in range(H)]
    wide = max(r[0] for r in rowrun)
    rows = [r for r in range(H) if rowrun[r][0] >= 0.8 * wide]
    top = [r for r in rows if r - rows[0] <= 15]
    bot = [r for r in rows if rows[-1] - r <= 15]
    return (min(left), max(left)), (min(right), max(right)), (min(top), max(top)), (min(bot), max(bot))


def groups(flags):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append(((start + i - 1) / 2.0, i - start))
            start = None
    return out


def calibrate(m):
    L, R, T, B = frame(m)
    # y ticks sticking out left of the y axis (8..60 px)
    out_len = np.zeros(m.shape[0], dtype=int)
    for r in range(T[0], B[1] + 1):
        n = 0
        while L[0] - 1 - n >= 0 and m[r, L[0] - 1 - n]:
            n += 1
        out_len[r] = n
    # the long ticks (about twice the minor ones) are at the decades 100, 1000, 1E4, and at the
    # bottom frame line labelled 50
    yt = [c for c, w in groups((out_len >= 22) & (out_len <= 60)) if w <= 20]
    yt = sorted(yt, reverse=True)  # bottom first
    if len(yt) != len(Y_LABELS):
        raise ValueError(f"found {len(yt)} labelled y ticks, expected {len(Y_LABELS)}")
    yaxis = dg.Axis("log10", list(zip(yt, Y_LABELS)))
    # x ticks below the x axis (8..60 px)
    down = np.zeros(m.shape[1], dtype=int)
    for c in range(L[0] - 5, R[1] + 6):
        n = 0
        while B[1] + 1 + n < m.shape[0] and m[B[1] + 1 + n, c]:
            n += 1
        down[c] = n
    xt = [c for c, w in groups((down >= 8) & (down <= 60)) if w <= 20]
    xt = sorted(xt)
    xvals = [-70.0 + 10.0 * k for k in range(len(xt))]
    if len(xt) != 6:
        raise ValueError(f"found {len(xt)} x ticks, expected 6 (-70 to -20)")
    xaxis = dg.Axis("linear", list(zip(xt, xvals)))
    return L, R, T, B, xaxis, yaxis


def read_line(image, at, side, index):
    gray = image.astype(float).mean(axis=2)
    m = gray < dg.dark_threshold(gray)
    L, R, T, B, xa, ya = calibrate(m)
    inner = np.zeros_like(m)
    inner[T[1] + 3: B[0] - 2, L[1] + 3: R[0] - 2] = m[T[1] + 3: B[0] - 2, L[1] + 3: R[0] - 2]
    # remove the minor ticks inside the frame (short marks along the y axis)
    inner[:, L[1] + 3: L[1] + 30] = False
    col = L[1] + 40 if side == "left" else R[0] - 40
    rs = dg._column_center(inner, col)
    rs = [r for r in rs if r[1] < 15]
    if index >= len(rs):
        raise ValueError(f"only {len(rs)} lines in column {col}")
    seed = (col, rs[index][0])
    traced = dg.trace(inner, seed, max_gap=12)
    thick = float(np.median([h for _, h, a in traced.values() if not a])) * 2
    # the lines are straight; a trace can follow another line after a shallow crossing, so the
    # straight line through the unambiguous traced stretch within 250 px of the seed (before any
    # crossing in these panels) guides the choice: in each column, the dark run nearest that
    # line, if within 3 line widths
    ks = sorted(k for k, v in traced.items() if not v[2] and abs(k - col) <= 250)
    guide = np.polyfit(ks, [traced[k][0] for k in ks], 1)
    path = {}
    for c in range(L[1] + 3, R[0] - 2):
        rs = dg._column_center(inner, c)
        if not rs:
            continue
        p = float(np.polyval(guide, c))
        r = min(rs, key=lambda q: abs(q[0] - p))
        if abs(r[0] - p) <= 3 * thick + r[1]:
            path[c] = (r[0], r[1], r[1] > 1.5 * thick)
    out = []
    for v in at:
        cx = xa.to_pixel(float(v))
        c = int(round(cx))
        if c not in path:
            near = [k for k in path if abs(k - c) <= 30]
            if not near:
                out.append({"x": float(v), "y": None, "note": "not on the traced line (outside the frame or lost)"})
                continue
            c = min(near, key=lambda k: abs(k - c))
        row, half, amb = path[c]
        # local slope (rows per column) carries the x calibration misfit into y
        ks = [k for k in path if abs(k - c) <= 40]
        slope = abs(np.polyfit(ks, [path[k][0] for k in ks], 1)[0]) if len(ks) > 5 else 0.0
        half = max(half, thick / 2.0) + 1.0 + ya.residual_px + slope * xa.residual_px
        y = ya.to_value(row)
        lo, hi = ya.to_value(row + half), ya.to_value(row - half)
        note = (f"traced from {side} seed (line {index} from top); y misfit {ya.residual_px:.1f} px, "
                f"x misfit {xa.residual_px:.1f} px" + ("; at a crossing, the interval spans the merged lines" if amb else ""))
        out.append({"x": float(v), "y": y, "lo": lo, "hi": hi, "px": [cx, row], "px_lo": row - half,
                    "px_hi": row + half, "note": note})
    return out
