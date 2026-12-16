"""This reading: panel A, curve diam.
Fig. 3 (p. 5), one panel, the whole curve (20-190 mmHg). The panel's box spans exactly
the labelled axis ends (x 0 to 200 mmHg; y as below, the right axis for diameters), so
the four spines are the calibration marks; the inward ticks at 50, 100 and 150 mmHg on
the bottom spine are added as further x marks to measure the misfit.

The curve is found at a seed column where its rank among the lines is fixed by the figure
(A, B at 180 mmHg: activation is the top line, diameter the bottom one; C, D: Cmeta S_CR
is the top line below its label at 170 mmHg, Cmyo T the middle line and Cshear tau the
lowest at 120 mmHg), then followed column by column along its recent slope (or, at a sharp vertex,
the one nearby run). Where another line or an arrow merges with it, the column is
ambiguous and left unread; the curve is followed through a short merge on its slope.

  panel  curve   seed
  A      act     x = 180, top line          y: activation, left axis 0.0-1.0
  A      diam    x = 180, bottom line       y: diameter, right axis 50-130 um
  B      act     x = 180, top line          y: activation, left axis 0.0-1.0
  B      diam    x = 180, bottom line       y: diameter, right axis 10-35 um
  C, D   meta    x = 170, top line below y = 14 (C) or 12 (D)    y: 0-20
  C, D   myo     x = 120, second line from the bottom            y: 0-20
  C, D   shear   x = 120, bottom line                            y: 0-20
"""
import math

import numpy as np

from boxgraph import digitize as D

PANEL = "A"
CURVE = "diam"
Y_RANGE = (50.0, 130.0)


def _groups(idx):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i != cur[-1] + 1):
            out.append((cur[0], cur[-1]))
            cur = []
        if i is not None:
            cur.append(i)
    return out


def _calibrate(image):
    gray = image.astype(float).mean(axis=2)
    d = gray < D.dark_threshold(gray)
    H, W = d.shape
    rowfrac, colfrac = d.mean(axis=1), d.mean(axis=0)
    rows = _groups([r for r in range(H) if rowfrac[r] > 0.45])
    cols = _groups([c for c in range(W) if colfrac[c] > 0.45])
    if len(rows) < 2 or len(cols) < 2:
        raise D.CalibrationError(f"spines found: {len(rows)} rows, {len(cols)} columns")
    top, bot = rows[0], rows[-1]
    left, right = cols[0], cols[-1]
    xl, xr = (left[0] + left[1]) / 2 + 0.5, (right[0] + right[1]) / 2 + 0.5
    yt, yb = (top[0] + top[1]) / 2 + 0.5, (bot[0] + bot[1]) / 2 + 0.5
    band = d[bot[0] - 25:bot[0] - 4, :]
    ticks = [((a + b) / 2 + 0.5) for a, b in _groups([c for c in range(left[1] + 10, right[0] - 10) if band[:, c].all()])]
    xmarks = [(xl, 0.0), (xr, 200.0)]
    if len(ticks) == 3:
        xmarks += [(t, v) for t, v in zip(ticks, (50.0, 100.0, 150.0))]
    xa = D.Axis("linear", xmarks)
    ya = D.Axis("linear", [(yb, Y_RANGE[0]), (yt, Y_RANGE[1])])
    inner = np.zeros_like(d)
    inner[top[1] + 6:bot[0] - 6, left[1] + 6:right[0] - 6] = d[top[1] + 6:bot[0] - 6, left[1] + 6:right[0] - 6]
    half = (left[1] - left[0] + 1) / 2
    return xa, ya, inner, half


def _track(m, c0, r0, half, max_gap=12, amb_limit=60, window=80):
    W = m.shape[1]
    path = {c0: (r0, half, False)}
    for step in (1, -1):
        hist, c, last, amb_run, alone = [(c0, r0)], c0, c0, 0, []
        while 0 <= c + step < W:
            c += step
            if abs(c - last) > max_gap + amb_run or amb_run > amb_limit:
                break
            near = [p for p in hist[-300:] if abs(p[0] - c) <= window]
            if len(near) >= 8 and (max(p[0] for p in near) - min(p[0] for p in near)) >= 15:
                k, b = np.polyfit([p[0] for p in near], [p[1] for p in near], 1)
                pred = k * c + b
            else:
                k, pred = 0.0, hist[-1][1]
            expect = half * math.sqrt(1 + k * k)
            reach = 6 + 0.4 * expect
            runs = D._column_center(m, c)
            cand = [r for r in runs if abs(r[0] - pred) <= reach + r[1]]
            vertex = False
            if not cand and amb_run == 0 and PANEL in "CD":
                # C, D: arrows touch the curves, so the vertex rule is the simple one: the
                # run still touching the last point (its height checked below)
                cand = [r for r in runs if abs(r[0] - hist[-1][1]) <= r[1] + 3 * half + 4]
            elif not cand and amb_run == 0 and last == c - step and len(alone) >= 40 and all(alone[-40:]):
                # a sharp vertex: the single run that touches the last point's run; the
                # slope is then estimated afresh from the points after the vertex
                cand = [r for r in runs if abs(r[0] - hist[-1][1]) <= r[1] + path[last][1] + 2]
                vertex = len(cand) == 1
                if vertex:
                    hist = hist[-1:]
            if not cand:
                continue
            if (PANEL in "AB" and len(cand) == 1 and not vertex and cand[0][1] > 1.6 * expect + 3 and amb_run == 0
                    and last == c - step and abs(cand[0][0] - hist[-1][1]) <= cand[0][1] + path[last][1] + 2
                    and len(alone) >= 40 and all(alone[-40:])):
                # the run grows because the line turns steeply at a vertex, not because
                # another line joins it: it touches the last point, and no other line came
                # within 60 px over the last 40 columns (a line that merges approaches first)
                vertex = True
                hist = hist[-1:]
            if len(cand) == 1 and (vertex or cand[0][1] <= 1.6 * expect + 3):
                gaps = [abs(r[0] - cand[0][0]) - r[1] - cand[0][1] for r in runs if r is not cand[0]]
                close = [g for g in gaps if g < 2 * half]
                alone.append(all(g > 60 for g in gaps))
                path[c] = (cand[0][0], cand[0][1], bool(close))
                hist.append((c, cand[0][0]))
                last, amb_run = c, 0
            else:
                path[c] = (pred, None, True)
                amb_run += 1
    return path


def _seed(m, xa, ya):
    if PANEL in "AB":
        col = int(math.floor(xa.to_pixel(180.0)))
        runs = D._column_center(m, col)
        r = runs[0] if CURVE == "act" else runs[-1]
        return col, r[0]
    if CURVE == "meta":
        # at 170 mmHg, clear of the label's arrow; the label itself lies above y = 14 (C)
        # or 12 (D)
        col = int(math.floor(xa.to_pixel(170.0)))
        cap = 14.0 if PANEL == "C" else 12.0
        lines = [r for r in D._column_center(m, col) if ya.to_value(r[0]) < cap]
        return col, lines[0][0]
    col = int(math.floor(xa.to_pixel(120.0)))
    runs = D._column_center(m, col)
    return col, (runs[-2] if CURVE == "myo" else runs[-1])[0]


def read(image, at):
    xa, ya, m, half = _calibrate(image)
    c0, r0 = _seed(m, xa, ya)
    path = _track(m, c0, r0, half)
    mis = max(xa.residual_px, ya.residual_px, 0.5)
    upp = abs(ya.b)
    out = []
    for x in at:
        col = int(math.floor(xa.to_pixel(float(x))))
        v = path.get(col)
        if v is None:
            out.append({"x": float(x), "y": None, "note": "the curve was not followed to this column"})
            continue
        if v[2] or v[1] is None:
            out.append({"x": float(x), "y": None, "note": "another line or an arrow touches the curve here"})
            continue
        centre, hh = v[0], v[1]
        y = ya.to_value(centre)
        e = (max(hh, half) + mis + 2) * upp
        out.append({"x": float(x), "y": y, "lo": y - e, "hi": y + e, "px": [col, centre],
                    "note": f"run half-height {hh:.1f} px"})
    return out
