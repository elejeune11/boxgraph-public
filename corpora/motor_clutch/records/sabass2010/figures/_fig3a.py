"""Fig. 3(a) (N = 25, xi* = 0.03, k+* = 10): a colour-coded speed histogram with two curves,
the dashed magenta mean-field <v>* and the solid yellow simulation <v>*, F_D* on the vertical
axis and v* on the horizontal one.

The heat map fills the plot box, so the box is the extent of the saturated (coloured) area
left of the colour bar. The axes are calibrated on the tick labels: on this MATLAB plot each
label is centred on its tick, so the centre of each label's dark glyphs gives the tick
position. y labels (left of the box) read 10, 12, ..., 26 from the bottom; x labels (below
the box) read 0, 100, ..., 800 from the left.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sabass2010_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def box(img):
    s = A.sat(img) > 80
    H, W = s.shape
    # columns that are mostly coloured (white dotted grid lines and the legend lower some)
    cols = [c for c in range(W) if s[:, c].mean() > 0.2]
    # the plot box is the first run of coloured columns (the colour bar is the second)
    runs = A._runs(np.isin(np.arange(W), cols))
    c0, c1 = runs[0]
    rows = [r for r in range(H) if s[r, c0:c1 + 1].mean() > 0.2]
    return dict(left=c0, right=c1, top=rows[0], bottom=rows[-1])


def _label_centres(mask, axis, gap):
    """Centres (along `axis`: 0 = rows, 1 = columns) of groups of dark pixels separated by
    more than `gap` empty lines."""
    prof = mask.any(axis=1 - axis)
    idx = np.nonzero(prof)[0]
    groups, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > gap:
            groups.append(cur)
            cur = []
        cur.append(i)
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        sl = mask[g[0]:g[-1] + 1, :] if axis == 0 else mask[:, g[0]:g[-1] + 1]
        w = sl.sum(axis=1 - axis).astype(float)
        out.append(g[0] + float((np.arange(len(w)) * w).sum() / w.sum()))
    return out


def setup(img):
    b = box(img)
    dark = A.gray(img) < 110
    # y labels: a band 2-16 px left of the box (the axis title lies further left)
    ylab = dark[b["top"] - 6:b["bottom"] + 6, b["left"] - 16:b["left"] - 2]
    yc = [b["top"] - 6 + p for p in _label_centres(ylab, 0, 2)]
    yc = sorted(A.regular(yc, tol=2.0), reverse=True)    # evenly spaced, from the bottom
    yax = A.Axis([(p, 10.0 + 2.0 * k) for k, p in enumerate(yc)])
    # x labels: a band 1-10 px below the box (the axis title and the colour-bar caption lie
    # lower), from just left of the box to just inside its right edge
    xlab = dark[b["bottom"] + 1:b["bottom"] + 10, b["left"] - 8:b["right"] - 4]
    xc = [b["left"] - 8 + p for p in _label_centres(xlab, 1, 4)]
    xc = A.regular(xc, tol=2.0)                         # evenly spaced labels only
    xax = A.Axis([(p, 100.0 * k) for k, p in enumerate(xc)])
    return b, xax, yax


def read_magenta(img, at):
    """The dashed magenta mean-field curve: F_D* (vertical) at given v* (horizontal). In a
    +-4 column window the magenta pixels form one group on the falling-rising branch right
    of v* = 100 (the steep branch at low v* lies further left)."""
    b, xax, yax = setup(img)
    m = magenta(img)
    out = []
    for x in at:
        c = xax.pixel(x)
        gs = [g for g in A.window_groups(m, int(round(c)), 4, b["top"] + 1, b["bottom"]) if len(g) >= 3]
        if len(gs) != 1:
            out.append({"x": x, "y": None, "note": f"{len(gs)} magenta groups in the window"})
            continue
        out.append(A.group_reading(xax, yax, x, c, gs[0], "magenta dashes"))
    return out


def read_yellow(img, at):
    """The solid yellow simulation curve read across: v* (horizontal) at given F_D*
    (vertical). In the three rows around the F_D* row, each row must hold exactly one
    yellow run starting right of v* = 100 (the low-speed part overlaps yellow heat-map
    cells); a line through the run centres gives the column at the F_D* row. The interval covers
    the run's half-width, the x calibration misfit and the y misfit times the local slope."""
    b, xax, yax = setup(img)
    m = yellow(img)
    c100 = xax.pixel(100.0)
    out = []
    for y in at:
        r = yax.pixel(y)
        ri = int(round(r))
        pts = []
        for rr in (ri - 1, ri, ri + 1):
            runs = [(a, e) for a, e in A._runs(m[rr, :]) if a > c100 and a >= b["left"] and e <= b["right"]]
            if len(runs) != 1:
                pts = None
                break
            a, e = runs[0]
            pts.append((rr, (a + e) / 2.0, (e - a + 1) / 2.0))
        if not pts:
            out.append({"x": y, "y": None, "note": "not exactly one yellow run right of v* = 100 in these rows"})
            continue
        rs = np.array([p[0] for p in pts], float)
        cs = np.array([p[1] for p in pts], float)
        slope, icpt = np.polyfit(rs, cs, 1)                 # columns per row
        cen = float(icpt + slope * r)
        half = max(p[2] for p in pts)
        err = half + 0.5 + max(xax.misfit, 0.5) + abs(slope) * max(yax.misfit, 0.5)
        v, lo, hi = xax.value(cen), xax.value(cen - err), xax.value(cen + err)
        out.append({"x": y, "y": float(v), "lo": float(lo), "hi": float(hi), "px": [cen, r],
                    "note": (f"yellow run half-width {half:.1f} px, slope {slope:.2f} col/row; x {xax.n} labels "
                             f"misfit {xax.misfit:.2f} px; y {yax.n} labels misfit {yax.misfit:.2f} px")})
    return out


def magenta(img):
    f = img.astype(float)
    return (f[..., 0] > 130) & (f[..., 2] > 130) & (f[..., 1] < 120)


def yellow(img):
    f = img.astype(float)
    return (f[..., 0] > 200) & (f[..., 1] > 200) & (f[..., 2] < 110) & (np.abs(f[..., 0] - f[..., 1]) < 45)
