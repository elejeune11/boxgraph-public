"""Shared reading code for Fig. 8C (PDF p. 12): PP amplification by three definitions against age,
mean (hollow circle) +/- SD (error bar with caps), one colour per definition: red PPb/(P1a - DBPa),
blue PPb/(P2a - DBPa), black PPb/(SBPa - DBPa) = PPamp. The three series are drawn side by side at
each age (red slightly left, blue on the age, black slightly right).

Calibration: the axes are found as in _lines.py (bottom and left spines, inward ticks checked against
the grey grid lines, matched to the labels 25-75 on x and 1-2.4 on y, the label 1 sitting on the
bottom spine); the largest tick misfit is reported and added to every interval.

Colour masks: red R > 150, G < 100, B < 100; blue B > 150, R < 100, G < 100; black max(R, G, B) < 90,
all inside the plot box (more than 40 px from the spines, so tick marks and the spines are left out)
and outside the legend box (the region above the lowest long dark row inside the box, within that
row's columns).

For each age the error-bar stem of the series' colour is the group of columns, within 1.5 yr of the
age, whose longest vertical run in the mask is longest (at least 60 px); its column is the group's
centre. The stem is that run joined with runs of 10 px or more in the same column within 80 px of
its ends (where another series' line or marker covers the stem). The bar ends are the stem's ends
moved inward by half the cap thickness (the vertical run 6-13 px right of the stem at each end), so
they mark the middle of each cap, each +/- 3 px. The marker centre
is found on the stem column, between the bar ends: for each candidate row and radius 14-28 px, the
share of 72 points on the circle that fall on mask pixels (within 2 px), less half the shares on the
circles 7 px inside and outside it (the marker is a hollow ring, so a thick line or stem that fills
everything scores low); the best-scoring circle, if at least 50% of its points are on ink, gives
the centre, +/- 3 px. A marker hidden behind another
series' marker scores lower; below 70% of its points on ink it is not read. Every interval also gets the y misfit + 1 px.
"""

import importlib.util
from pathlib import Path

import numpy as np


def _lines():
    spec = importlib.util.spec_from_file_location("charlton2019_lines", Path(__file__).with_name("_lines.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def read_spec(image, at, spec):
    L = _lines()
    cal = L.calibrate(image, {"x": spec["x"], "y": spec["y"], "y0_on_spine": True})
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    top, bottom, left, right = cal["box"]
    rgb = image[..., :3].astype(int)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    col = spec["color"]
    if col == "red":
        m = (R > 150) & (G < 100) & (B < 100)
    elif col == "blue":
        m = (B > 150) & (R < 100) & (G < 100)
    else:
        m = np.maximum(np.maximum(R, G), B) < 90
    box = np.zeros_like(m)
    box[top + 3:bottom - 40, left + 40:right - 3] = True
    dark = cal["dark"]
    legend_rows = []
    for r in range(top + 3, bottom - 40):
        rs = [x for x in _runs(dark[r, left + 40:right]) if x[1] - x[0] > 0.25 * (right - left)]
        if rs:
            legend_rows.append((r, left + 40 + rs[0][0], left + 40 + rs[0][1]))
    if legend_rows:
        r, a, b = max(legend_rows)
        box[:r + 8, a - 8:b + 8] = False
    m &= box
    longest = np.array([max([b - a for a, b in _runs(m[:, c])] or [0]) for c in range(m.shape[1])])
    out = []
    for x in at:
        c0 = (x - xa) / xb
        w = 1.5 / xb
        cs = [c for c in range(int(c0 - w), int(c0 + w) + 1) if 0 <= c < m.shape[1] and longest[c] >= 60]
        if not cs:
            out.append({"x": x, "y": None, "note": "no error bar of this colour near this age"})
            continue
        best = max(longest[c] for c in cs)
        grp = [c for c in cs if longest[c] >= best - 4]
        sc = int(round(np.median(grp)))
        runs = _runs(m[:, sc])
        run = max(runs, key=lambda r: r[1] - r[0])
        a, b = run
        # pieces of the same stem broken where another series' line or marker covers it
        changed = True
        while changed:
            changed = False
            for r0, r1 in runs:
                if r1 <= a and a - r1 <= 80 and r1 - r0 >= 10:
                    a, changed = r0, True
                elif r0 >= b and r0 - b <= 80 and r1 - r0 >= 10:
                    b, changed = r1, True
        ytop, ybot = float(a), float(b - 1)
        # the bar ends at the middle of each cap: half the cap's thickness inside the stem's ends
        for side in (1, -1):
            caps = []
            for dc in range(6, 14):
                cc = sc + side * dc
                for r0, r1 in _runs(m[:, cc]):
                    if r0 <= ytop + 1 and r1 >= ytop:
                        caps.append(("t", r1 - r0))
                    if r0 <= ybot + 1 and r1 - 1 >= ybot - 1:
                        caps.append(("b", r1 - r0))
            tt = [t for k, t in caps if k == "t" and t < 30]
            bt = [t for k, t in caps if k == "b" and t < 30]
            if tt and side == 1:
                ytop += (np.median(tt) - 1) / 2.0
            if bt and side == 1:
                ybot -= (np.median(bt) - 1) / 2.0
        ang = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        dil = m.copy()
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                dil |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
        def on(row, rad, mask):
            px = np.round(sc + rad * np.cos(ang)).astype(int)
            py = np.round(row + rad * np.sin(ang)).astype(int)
            ok = (py >= 0) & (py < m.shape[0]) & (px >= 0) & (px < m.shape[1])
            return mask[py[ok], px[ok]].mean() if ok.any() else 0.0

        bestc = None
        for rad in range(14, 29):
            for row in range(int(ytop) + 5, int(ybot) - 4):
                s_on = on(row, rad, dil)
                s = s_on - 0.5 * (on(row, rad - 7, m) + on(row, rad + 7, m))
                if bestc is None or s > bestc[0]:
                    bestc = (s, row, rad, s_on)
        pad = 3.0 + ym + 1.0
        bar = {"bar_lo": float(ya + yb * ybot), "bar_hi": float(ya + yb * ytop),
               "bar_lo_outer": float(ya + yb * (ybot + pad)), "bar_hi_outer": float(ya + yb * (ytop - pad)),
               "px_lo": float(ybot), "px_hi": float(ytop)}
        if bestc is None or bestc[3] < 0.7:
            out.append({"x": x, "y": None, "note": f"marker not found on the stem at column {sc}", **bar})
            continue
        _, row, rad, s = bestc
        v1, v2 = ya + yb * (row - pad), ya + yb * (row + pad)
        out.append({"x": x, "y": float(ya + yb * row), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                    "px": [float(sc), float(row)], **bar,
                    "note": f"{col} stem at column {sc} ({(sc * xb + xa) - x:+.2f} yr from the age), circle r {rad} px, "
                            f"{s:.0%} of its points on ink; x misfit {xm:.1f} px, y misfit {ym:.1f} px"})
    return out
