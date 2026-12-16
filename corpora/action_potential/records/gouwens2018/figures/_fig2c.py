"""Fig. 2c (page 4): histograms of effective Cm for spiny (blue) and aspiny (green) models, drawn as
two overlapping translucent histograms. Where both have counts the overlap shows teal; above it the
taller one shows in its own colour. So in each bin: the top of the bar ink (contiguous with the axis)
is the taller count, the top of the teal part the shorter one; which is which is told by the colour
just below the top (blue: spiny taller; light green: aspiny taller; teal: equal). A bin with only
one colour and no teal has 0 for the other.
Calibration as in _hist.py: y from the label centres 0, 10, 20 (averaged with a second calibration
that puts 0 at the centre of the axis line, the interval covering both); x from the centres of the only
two labels, 2.5 and 5.0 (no misfit can be estimated from two labels; +-6 px is allowed for label
centring). Bin edges from the jumps of both profiles, fitted to a regular lattice (min width 25 px, so
the legend box edge touching one bar is dropped)."""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_hist", Path(__file__).with_name("_hist.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)


def read(image, at, which):
    rgb = image[..., :3].astype(int)
    r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dark = mx < 90
    col = (mx - mn > 18) & ~dark
    blue = col & (b_ > r_ + 30) & (b_ > g_ + 10)
    teal = col & (r_ < 150) & (g_ > r_ + 30) & (b_ > r_ + 15)
    green = col & (r_ >= 150) & (g_ > r_ + 25) & (g_ > b_ + 15)
    cs = dark.sum(axis=0)
    yax = int(cs.argmax())
    rs = dark[:, yax + 20:].sum(axis=1)
    axis_rows = [r for r in np.nonzero(rs > 0.8 * rs.max())[0] if abs(r - rs.argmax()) < 20]
    a_top, a_bot = min(axis_rows), max(axis_rows)
    a_mid = (a_top + a_bot) / 2.0
    ylab = sorted(H.label_centres(dark[:, yax - 230:yax - 15], 0, 40, 20))
    fy_a, mis_a = H.fit(ylab, [20.0, 10.0, 0.0])
    fy_b, mis_b = H.fit(ylab[:2] + [a_mid], [20.0, 10.0, 0.0])
    fy = (fy_a + fy_b) / 2.0
    ymis = max(mis_a, mis_b)
    trows = [t for t in H.runs(dark[a_bot + 20:, yax - 60:].any(axis=1)) if t[1] - t[0] > 20]
    r0, r1 = trows[0][0] + a_bot + 20, trows[0][1] + a_bot + 21
    xlab = [c + yax - 60 for c in H.label_centres(dark[r0:r1, yax - 60:], 1, 20, 60)]
    fx, _ = H.fit(xlab, [2.5, 5.0])
    W = dark.shape[1]
    p_all, p_teal = np.zeros(W), np.zeros(W)
    for c in range(yax + 15, W):
        if col[a_top - 3:a_top, c].all():
            p_all[c] = a_top - H.runs(col[:a_top, c])[-1][0]
        if teal[a_top - 3:a_top, c].all():
            p_teal[c] = a_top - H.runs(teal[:a_top, c])[-1][0]
    ink = np.nonzero(p_all > 0)[0]
    first, last = int(ink.min()), int(ink.max())
    edges = [first - 0.5, last + 0.5] + [j for j in H.jumps(p_all) + H.jumps(p_teal) if first < j < last]
    e0, w = H.lattice(edges, first, last, min_w=25)
    nb = int(round((last + 0.5 - e0) / w))
    per = abs(fy[0])
    out = []
    for k in range(nb):
        cq = int(round(e0 + (k + 0.25) * w))
        cc = e0 + (k + 0.5) * w
        x = float(np.polyval(fx, cc))
        xs = 6 * abs(fx[0])
        ha, ht = p_all[cq], p_teal[cq]
        if ha == 0:
            out.append({"x": x, "y": 0.0, "lo": 0.0, "hi": 0.3, "px": [cq, a_top], "note": "no bar"})
            continue
        top = int(a_top - ha)
        below = top + 4
        kind = "blue" if blue[below, cq] else ("green" if green[below, cq] else ("teal" if teal[below, cq] else "?"))
        mine = {"spiny": "blue", "aspiny": "green"}[which]
        if kind == "teal" or kind == mine:
            h = ha
        elif kind == "?":
            out.append({"x": x, "y": None, "note": f"colour at the bar top not recognised (column {cq})"})
            continue
        else:
            h = ht
        if h == 0:
            out.append({"x": x, "y": 0.0, "lo": 0.0, "hi": 0.3, "px": [cq, a_top], "note": f"only the other colour ({kind})"})
            continue
        row = a_top - h
        y = float(np.polyval(fy, row))
        d = 2 * per + ymis + abs(np.polyval(fy_a, row) - np.polyval(fy_b, row)) / 2.0
        out.append({"x": x, "y": y, "lo": y - d, "hi": y + d, "px": [cq, row],
                    "note": f"bin {k + 1} (width {w * abs(fx[0]):.3f}, centre +-{xs:.3f}); top colour {kind}"})
    return out
