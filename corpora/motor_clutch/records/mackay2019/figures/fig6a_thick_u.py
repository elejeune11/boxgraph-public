"""Fig. 6 (p. 11): the branches of the stress bifurcation diagram, area against sigma.

PANEL "A" (region 2) or "B" (region 3); WHAT selects the line:
  thick_solid  - A_s*, [Ligand] = 8050 um^-2 (thick lines, caption);
  thin_solid   - A_s*, [Ligand] = 2012.5 um^-2 (thin lines);
  thick_dashed - A_u*, thick; thin_dashed - A_u*, thin;
  gray         - the gray line A-tilde* (panel B only).
Axes. x: the y axis line is the label 0 kPa; the numbered x ticks are found by find_axes (the long and
short ticks both; the short ones also include the sigma_t and sigma_c marks): panel A uses the ticks
under 200 and 600, panel B those under 100, 200 and 400, identified as the ticks nearest the expected
fraction of the axis length; the fit's misfit checks them. y: panel A uses the four long ticks beside
0.008, 0.006, 0.004, 0.002 um^2. Panel B has evenly spaced ticks every 0.0005 um^2; the lowest tick
found is 0.0005 (the 0.000 tick is under the dashed A = 0 line) and the rest are counted up from it.
Lines: dark ink (gray < 100) inside the plot, away from the axes, the A = 0 line and the region above
the highest data (arrow and "Stability"). Thick ink is what survives an opening with a disc of
diameter 11 px (the slanted thick dashes are narrower than a 13 px square along the vertical);
thin ink is dark ink farther than 3 px from thick ink. Long vertical runs (> 120 px: the arrows and the
dotted sigma_c line) are dropped. Solid lines are read in the column at x (thick_solid: the topmost
thick run; thin_solid: the topmost thin run below the thick solid line). Dashed lines leave gaps, so
their runs within +-25 columns are collected (thick_dashed: thick runs below the thick solid one;
thin_dashed: thin runs below the thin solid one) and a straight line is fitted to the centres; the value
is that line at x. The gray line is the light-gray ink (140-215, eroded 3 x 3). The labels and arrows
are avoided by the choice of x positions. The interval covers the run's half-height (plus any fit
residual), half a pixel, the slope times the x misfit and the y misfit.
"""
import math

import numpy as np
from scipy import ndimage
from boxgraph.digitize import Axis, find_axes

PANEL = "A"
WHAT = "thick_dashed"


def _runs(col):
    idx = np.nonzero(col)[0]
    if idx.size == 0:
        return []
    cuts = np.nonzero(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return [((s + e) / 2 + 0.5, (e - s + 1) / 2) for s, e in zip(starts, ends)]


def _axes(f):
    c0 = f.y_axis_col
    cands = sorted(f.x_ticks + f.x_minor)
    right = max(cands)
    if PANEL == "A":
        want = {200.0: 1 / 3, 600.0: 1.0}
    else:
        want = {100.0: 0.25, 200.0: 0.5, 400.0: 1.0}
    span = right - c0
    marks = [(c0, 0.0)]
    for v, frac in want.items():
        p = min(cands, key=lambda c: abs(c - (c0 + frac * span)))
        marks.append((p, v))
    xa = Axis("linear", marks)
    if PANEL == "A":
        yt = sorted(f.y_ticks)
        if len(yt) != 4:
            raise ValueError(f"expected 4 long y ticks, found {yt}")
        ya = Axis("linear", list(zip(yt, [0.008, 0.006, 0.004, 0.002])))
    else:
        yt = sorted(f.y_ticks, reverse=True)
        if len(yt) < 15:
            raise ValueError("too few y ticks")
        step = float(np.median(-np.diff(yt)))
        ya = Axis("linear", [(p, 0.0005 * (1 + round((yt[0] - p) / step))) for p in yt])
    return xa, ya


def _masks(image, f, ya):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 100
    dark[:, : int(f.y_axis_col + 25)] = False
    zero = ya.to_pixel(0.0)
    dark[int(zero - 25):, :] = False
    top = ya.to_pixel(0.0072 if PANEL == "A" else 0.0098)
    dark[: int(top), :] = False
    lab, n = ndimage.label(dark)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h > 120 and w < 40:
            dark[sl][lab[sl] == i + 1] = False
    yy, xx = np.ogrid[-5:6, -5:6]
    thick = ndimage.binary_opening(dark, structure=(xx * xx + yy * yy) <= 25)   # disc, any slope
    near = ndimage.binary_dilation(thick, structure=np.ones((7, 7), bool))
    thin = dark & ~near
    light = ndimage.binary_erosion((gray > 140) & (gray < 215), structure=np.ones((3, 3), bool))
    light[:, : int(f.y_axis_col + 25)] = False
    return thick, thin, light


def _fit(pts, pc):
    pts = np.array(pts)
    med = np.median(pts[:, 1])
    pts = pts[np.abs(pts[:, 1] - med) < 60]
    if len(pts) < 4 or np.ptp(pts[:, 0]) < 8:
        return None
    A = np.c_[pts[:, 0] + 0.5 - pc, np.ones(len(pts))]
    coef, *_ = np.linalg.lstsq(A, pts[:, 1], rcond=None)
    resid = float(np.max(np.abs(A @ coef - pts[:, 1])))
    return coef[1], float(np.max(pts[:, 2])), coef[0], resid, len(pts)


def read(image, at):
    f = find_axes(image)
    xa, ya = _axes(f)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    thick, thin, light = _masks(image, f, ya)
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        res, note = None, ""
        if WHAT in ("thick_solid", "thin_solid", "gray"):
            if WHAT == "gray":
                rs = _runs(light[:, col])
                grow = 1.0
            elif WHAT == "thick_solid":
                rs = _runs(thick[:, col])[:1]
                grow = 0.0
            else:
                ts = _runs(thick[:, col])
                floor = ts[0][0] if ts else 0.0
                rs = [r for r in _runs(thin[:, col]) if r[0] > floor][:1]
                grow = 0.0
            if rs:
                centre, half = rs[0]
                half += grow
                nb = []
                for d in (-3, 3):
                    m = light if WHAT == "gray" else (thick if WHAT == "thick_solid" else thin)
                    q = [r for r in _runs(m[:, col + d]) if abs(r[0] - centre) < 30]
                    nb.append(q[0][0] if q else None)
                slope = (nb[1] - nb[0]) / 6 if None not in nb else 0.0
                res = (centre, half, slope, 0.0)
                note = f"half-height {half:.1f} px, slope {slope:.2f}"
        else:
            pts = []
            for c in range(col - 25, col + 26):
                ts = _runs(thick[:, c])
                if WHAT == "thick_dashed":
                    pts += [(c, r[0], r[1]) for r in ts[1:]]
                else:
                    floor = ts[0][0] if ts else 0.0
                    th = [r for r in _runs(thin[:, c]) if r[0] > floor]
                    pts += [(c, r[0], r[1]) for r in th[1:]]
            fit = _fit(pts, pc) if pts else None
            if fit:
                centre, half, slope, resid, n = fit
                res = (centre, half, slope, resid)
                note = f"{n} dash columns, fit residual {resid:.1f} px, slope {slope:.2f}"
        if res is None:
            out.append({"x": float(x), "y": None, "note": "line not found in this column"})
            continue
        centre, half, slope, resid = res
        h = half + resid + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h, "note": note})
    return out
