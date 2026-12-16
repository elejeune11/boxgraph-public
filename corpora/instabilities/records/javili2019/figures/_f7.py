"""Fig. 7 (p. 14), centre column ("comparison"): shared reading code.

The figure is a low-resolution raster (each source pixel spans about 4-5 px at 1400 dpi), so lines are
blurred. Plane stress is the blue line and plane strain the black one (labelled by arrows in the
panels). Everything below is found in the image.

Main panels (1400 dpi):
- frame: the rows and columns with a run of mid-grey ink (grey < 215) over 60% of the crop.
- gridlines: light-grey dotted lines (grey 215-242). A light-pixel profile across the frame interior
  gives peaks; the evenly spaced set (regular spacing within 1.5%) is the gridlines. Inset frames
  and dashed connectors give peaks off that set.
  g_cr panel: the two strongest gridlines are the printed 0.4 and 0.8 (rows) and 10 and 100 (columns,
  log axis); the left frame is the printed 1. l_cr/h panel: four evenly spaced rows are the printed
  35, 25, 15, 5 (top to bottom) and four columns are 2, 4, 6, 8, of which 2, 4, 6 are printed
  and used; the fourth (its label hidden by the inset's 7.25 and the axis title) is only checked.
- curves: blue = blue minus red > 40; black = grey < 120 and not bluish. At each requested x, the blue
  run is the blue curve; the black curve is the black run nearest the blue one (within 120 px), so
  labels, arrows and inset frames in the same column are not taken (the
  blue curve is the largest connected blue blob, so the insets' blue lines are not taken either). Interval: half the run height,
  the calibration misfits and the slope times the x misfit.

Insets (4000 dpi): the inset frame (dark grey, grey < 215 over 45% of the crop) carries the printed
labels at its corners: left and right frame lines are the printed lower and upper x, bottom and top
lines the printed lower and upper y. The g_cr inset magnifies the log x axis of the main panel, so its
x axis is taken as logarithmic (see figures.md); the l_cr/h insets are linear like their main panel.
"""
import math

import numpy as np
from scipy import ndimage


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _centre(g):
    return (g[0] + g[-1]) / 2 + 0.5


def _regular(c, tol_frac=0.015, tol_px=4.0):
    """Largest evenly spaced subset of candidate positions."""
    c = sorted(c)
    best = []
    for i in range(len(c)):
        for j in range(i + 1, len(c)):
            step = c[j] - c[i]
            mem = [c[i], c[j]]
            while True:
                t = mem[-1] + step
                near = [x for x in c if abs(x - t) <= max(tol_px, tol_frac * step)]
                if not near:
                    break
                mem.append(min(near, key=lambda x: abs(x - t)))
            if len(mem) > len(best):
                best = mem
    return best


def frame(image, frac):
    g = image.astype(float).mean(axis=2)
    ink = g < 215
    rows = [r for r in range(g.shape[0]) if ink[r].sum() > frac * g.shape[1]]
    cols = [c for c in range(g.shape[1]) if ink[:, c].sum() > frac * g.shape[0]]
    rg, cg = _groups(rows), _groups(cols)
    return dict(g=g, top=_centre(rg[0]), bottom=_centre(rg[-1]), left=_centre(cg[0]), right=_centre(cg[-1]),
                r_in=(rg[0][-1] + 1, rg[-1][0]), c_in=(cg[0][-1] + 1, cg[-1][0]))


def _peaks(F, axis):
    g = F["g"]
    r0, r1 = F["r_in"][0] + 15, F["r_in"][1] - 15
    c0, c1 = F["c_in"][0] + 15, F["c_in"][1] - 15
    box = g[r0:r1, c0:c1]
    light = (box >= 215) & (box <= 242)
    p = ndimage.uniform_filter1d(light.mean(axis=1 if axis == "rows" else 0), 5)
    mx = ndimage.maximum_filter1d(p, 31)
    off = r0 if axis == "rows" else c0
    return [(i + off + 0.5, float(p[i])) for i in range(len(p)) if p[i] == mx[i] and p[i] > 0.1]


def _fit(ps, vs, log=False):
    vs = [math.log10(v) for v in vs] if log else list(vs)
    b, a = np.polyfit(ps, vs, 1)
    mis = max(0.5, float(np.max(np.abs(np.array(ps) - (np.array(vs) - a) / b))))
    return dict(a=a, b=b, mis=mis, log=log)


def to_val(ax, p):
    u = ax["a"] + ax["b"] * p
    return 10 ** u if ax["log"] else u


def to_px(ax, v):
    u = math.log10(v) if ax["log"] else v
    return (u - ax["a"]) / ax["b"]


def calibrate_main(image, panel):
    F = frame(image, 0.6)
    rp, cp = _peaks(F, "rows"), _peaks(F, "cols")
    if panel == "g":
        rows = sorted(p for p, s in sorted(rp, key=lambda t: -t[1])[:2])
        cols = sorted(p for p, s in sorted(cp, key=lambda t: -t[1])[:2])
        y = _fit(rows, [0.8, 0.4])
        x = _fit([F["left"]] + cols, [1.0, 10.0, 100.0], log=True)
        note = f"y from gridlines 0.8, 0.4 (rows {rows[0]:.0f}, {rows[1]:.0f}); x from the left frame (1) and gridlines 10, 100"
    else:
        rows = _regular([p for p, _ in rp])
        cols = _regular([p for p, _ in cp])
        if len(rows) != 4 or len(cols) != 4:
            raise ValueError(f"expected four evenly spaced gridlines each way, found {len(rows)} rows, {len(cols)} columns")
        y = _fit(rows, [35.0, 25.0, 15.0, 5.0])
        # the fourth column gridline has no printed label (the inset's 7.25 and the axis title sit below
        # it): x is fitted on the labelled 2, 4, 6 and the fourth is checked against 8
        x = _fit(cols[:3], [2.0, 4.0, 6.0])
        off8 = abs(cols[3] - to_px(x, 8.0))
        note = f"y from gridlines 35, 25, 15, 5; x from gridlines 2, 4, 6 (the unlabelled fourth is {off8:.1f} px from 8)"
    note += f"; misfit x {x['mis']:.2f} px, y {y['mis']:.2f} px"
    return F, x, y, note


def calibrate_inset(image, x_lo, x_hi, y_lo, y_hi, xlog):
    F = frame(image, 0.45)
    x = _fit([F["left"], F["right"]], [x_lo, x_hi], log=xlog)
    y = _fit([F["bottom"], F["top"]], [y_lo, y_hi])
    # two marks fit exactly; the misfit is how well the frame line centre is placed: half its thickness
    half = max(F["c_in"][0] - F["left"], F["r_in"][0] - F["top"], F["right"] - F["c_in"][1],
               F["bottom"] - F["r_in"][1])
    x["mis"] = y["mis"] = max(0.5, float(half))
    note = (f"inset frame: x {x_lo:g} to {x_hi:g} ({'log' if xlog else 'linear'}), y {y_lo:g} to {y_hi:g}; "
            f"frame line half-thickness {x['mis']:.1f} px taken as the misfit")
    return F, x, y, note


def _masks(image):
    rgb = image.astype(int)
    g = rgb.mean(axis=2)
    blue = (rgb[..., 2] - rgb[..., 0] > 40) & (rgb[..., 2] - rgb[..., 1] > 40)
    black = (g < 120) & ~(rgb[..., 2] - rgb[..., 0] > 20)
    return blue, black


def _runs(mask, col, r0, r1):
    rows = np.nonzero(mask[r0:r1, col])[0] + r0
    return [((g[0] + g[-1]) / 2 + 0.5, (g[-1] - g[0] + 1) / 2) for g in _groups(rows)]


def read(image, at, which, F, x, y, note, max_sep=None):
    """max_sep: on a main panel, the black curve is the black run nearest the blue one within this many
    px (labels and arrows lie farther away); in an inset (None) any black run inside the frame counts.
    On a main panel the blue curve is the largest connected blue blob (inset lines are separate)."""
    blue, black = _masks(image)
    r0, r1 = F["r_in"][0] + 3, F["r_in"][1] - 3
    if max_sep is not None:
        lab, n = ndimage.label(blue, structure=np.ones((3, 3)))
        sizes = ndimage.sum(blue, lab, range(1, n + 1))
        blue = lab == (1 + int(np.argmax(sizes)))
    out = []
    for xv in at:
        pc = to_px(x, xv)
        col = int(math.floor(pc))
        br = _runs(blue, col, r0, r1)
        if not br:
            out.append({"x": xv, "y": None, "note": "no blue line in this column"})
            continue
        bc = max(br, key=lambda t: t[1])
        if which == "blue":
            centre, half = bc
            m = blue
        else:
            kr = [t for t in _runs(black, col, r0, r1) if max_sep is None or abs(t[0] - bc[0]) <= max_sep]
            if not kr:
                out.append({"x": xv, "y": None, "note": f"no black line within {max_sep} px of the blue one"})
                continue
            centre, half = min(kr, key=lambda t: abs(t[0] - bc[0]))
            m = black
        nb = [min(_runs(m, col + k, r0, r1) or [(centre, 0)], key=lambda t: abs(t[0] - centre))[0] for k in (-3, 3)]
        slope = (nb[1] - nb[0]) / 6
        h = half + 0.5 + abs(slope) * (abs(pc - col - 0.5) + x["mis"]) + y["mis"]
        a, b = to_val(y, centre - h), to_val(y, centre + h)
        out.append({"x": xv, "y": to_val(y, centre), "lo": min(a, b), "hi": max(a, b), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": note})
    return out
