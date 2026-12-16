"""This reading: the 40 ul/min curve.
Fig. 1 (p. 4): one of the five model curves, counted from the top in the column at
x = 125 mmHg: 0 passive, 1 = 60 ul/min, 2 = 40 ul/min, 3 = 20 ul/min, 4 = no flow.
Axes are calibrated on the inward ticks of the bottom (20..120 mmHg) and left
(20..180 um) spines; the curve is traced leftwards from that column."""
import math

import numpy as np

from boxgraph import digitize as D

WHICH = 2
X_LABELS = [20.0, 40.0, 60.0, 80.0, 100.0, 120.0]
Y_LABELS = [20.0 * i for i in range(1, 10)]


def _groups(idx):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i != cur[-1] + 1):
            out.append((cur[0] + cur[-1]) / 2 + 0.5)
            cur = []
        if i is not None:
            cur.append(i)
    return out


def _calibrate(image):
    gray = image.astype(float).mean(axis=2)
    d = gray < D.dark_threshold(gray)
    H, W = d.shape
    rowfrac, colfrac = d.mean(axis=1), d.mean(axis=0)
    xs_rows = [r for r in range(H // 2, H) if rowfrac[r] > 0.5]
    top_rows = [r for r in range(0, H // 2) if rowfrac[r] > 0.5]
    ys_cols = [c for c in range(0, W // 2) if colfrac[c] > 0.5]
    right_cols = [c for c in range(W // 2, W) if colfrac[c] > 0.5]
    rs0, cs1 = min(xs_rows), max(ys_cols)
    band = d[rs0 - 30:rs0 - 6, :]
    xt = _groups([c for c in range(cs1 + 20, W) if band[:, c].all()])
    band = d[:, cs1 + 6:cs1 + 30]
    yt = sorted(_groups([r for r in range(0, rs0 - 20) if band[r, :].all()]), reverse=True)
    if len(xt) < len(X_LABELS) or len(yt) != len(Y_LABELS):
        raise D.CalibrationError(f"ticks found: x {len(xt)}, y {len(yt)}")
    xa = D.Axis("linear", list(zip(xt[:len(X_LABELS)], X_LABELS)))
    ya = D.Axis("linear", list(zip(yt, Y_LABELS)))
    inner = np.zeros_like(d)
    r_top = max(top_rows) + 40 if top_rows else 40
    c_right = min(right_cols) - 40 if right_cols else W - 40
    inner[r_top:rs0 - 40, cs1 + 40:c_right] = d[r_top:rs0 - 40, cs1 + 40:c_right]
    return xa, ya, inner


def _track(m, c_start, r_start, c_end, typical):
    """Follow a smooth thin line leftwards. A column counts only if it has a thin run
    (no thicker than a line crossing at a moderate slope) near the extrapolated position;
    markers, steep arrows and crossings are bridged by extrapolation and left unread."""
    path = {}
    hist = [(c_start, r_start)]
    c = c_start
    while c > c_end:
        c -= 1
        recent = hist[-80:]
        if len(recent) >= 10:
            cc = np.array([p[0] for p in recent], float)
            rr = np.array([p[1] for p in recent], float)
            k, b = np.polyfit(cc, rr, 1)
            pred = k * c + b
        else:
            k, pred = 0.0, hist[-1][1]
        gap = hist[-1][0] - c
        reach = 6 + abs(k) * gap * 0.5 + 0.02 * gap
        ok = [r for r in D._column_center(m, c)
              if abs(r[0] - pred) <= reach + r[1] and r[1] <= 1.5 * typical * math.sqrt(1 + k * k) + 2]
        if len(ok) == 1:
            path[c] = ok[0]
            hist.append((c, ok[0][0]))
        if gap > 400:
            break
    return path


def read(image, at):
    xa, ya, m = _calibrate(image)
    cs = int(xa.to_pixel(125.0))
    runs = [r for r in D._column_center(m, cs) if r[1] < 20]
    if len(runs) != 5:
        return [{"x": float(x), "y": None, "note": f"found {len(runs)} curves at x = 125, expected 5"} for x in at]
    typical = float(np.median([r[1] for r in runs]))
    path = _track(m, cs, runs[WHICH][0], int(xa.to_pixel(10.0)), typical)
    upp = abs(ya.b)
    mis = max(xa.residual_px, ya.residual_px, 0.5)
    out = []
    for x in at:
        col = int(math.floor(xa.to_pixel(float(x))))
        if col == cs:
            path[col] = runs[WHICH]
        if col not in path:
            out.append({"x": float(x), "y": None, "note": "a marker, an arrow or another curve covers the line here"})
            continue
        centre, half = path[col]
        y = ya.to_value(centre)
        h = (half + mis + 2) * upp
        out.append({"x": float(x), "y": y, "lo": y - h, "hi": y + h, "px": [col, centre],
                    "note": f"line half-width {half:.1f} px"})
    return out
