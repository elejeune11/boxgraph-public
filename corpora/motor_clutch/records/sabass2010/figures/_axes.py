"""Shared reading code for the sabass2010 figures (MATLAB line plots, read at 110 dpi).

Everything is found in the rendered crop:
  frame:  the plot box, the longest dark horizontal and vertical lines;
  ticks:  short dark strokes just inside one frame edge (MATLAB draws ticks inward);
  curves: pixels of the curve's colour in a column, the frame and ticks excluded.
The reading files give only the printed tick labels matched to the ticks, and which curve.
"""
import math

import numpy as np


def gray(img):
    return img.astype(float).mean(axis=2)


def sat(img):
    f = img.astype(float)
    return f.max(axis=2) - f.min(axis=2)


def ink(img, thr=150.0, max_sat=60.0):
    """Dark, unsaturated pixels: black lines, dashes and text."""
    return (gray(img) < thr) & (sat(img) < max_sat)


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


def frame(img, frac=0.6):
    """Frame lines: rows/columns whose longest dark run covers `frac` of the crop.
    Returns the outermost such lines of the plot box (left, right, top, bottom), as the
    centre of each group of adjacent lines."""
    d = gray(img) < 160
    H, W = d.shape
    rows = [r for r in range(H) if max((b - a + 1 for a, b in _runs(d[r])), default=0) >= frac * W * 0.8]
    cols = [c for c in range(W) if max((b - a + 1 for a, b in _runs(d[:, c])), default=0) >= frac * H * 0.8]

    def groups(idx):
        gs = []
        for i in idx:
            if gs and i == gs[-1][-1] + 1:
                gs[-1].append(i)
            else:
                gs.append([i])
        return gs

    rg, cg = groups(rows), groups(cols)
    c = lambda g: (g[0] + g[-1]) / 2.0
    return dict(top=c(rg[0]), bottom=c(rg[-1]), left=c(cg[0]), right=c(cg[-1]),
                top_in=rg[0][-1] + 1, bottom_in=rg[-1][0] - 1, left_in=cg[0][-1] + 1, right_in=cg[-1][0] - 1)


def ticks(img, fr, edge, depth=(1, 3), thr=170.0):
    """Centres of short dark strokes in a band `depth` px inside a frame edge."""
    g = gray(img)
    d0, d1 = depth
    if edge == "left":
        band = g[fr["top_in"] + 2:fr["bottom_in"] - 1, fr["left_in"] + d0 - 1:fr["left_in"] + d1]
        prof, off = band.min(axis=1), fr["top_in"] + 2
    elif edge == "right":
        band = g[fr["top_in"] + 2:fr["bottom_in"] - 1, fr["right_in"] - d1 + 1:fr["right_in"] - d0 + 2]
        prof, off = band.min(axis=1), fr["top_in"] + 2
    elif edge == "bottom":
        band = g[fr["bottom_in"] - d1 + 1:fr["bottom_in"] - d0 + 2, fr["left_in"] + 2:fr["right_in"] - 1]
        prof, off = band.min(axis=0), fr["left_in"] + 2
    else:
        band = g[fr["top_in"] + d0 - 1:fr["top_in"] + d1, fr["left_in"] + 2:fr["right_in"] - 1]
        prof, off = band.min(axis=0), fr["left_in"] + 2
    out = []
    for a, b in _runs(prof < thr):
        if b - a <= 3:
            w = 255.0 - prof[a:b + 1]
            out.append(off + float((np.arange(a, b + 1) * w).sum() / w.sum()))
    return out


def regular(pos, n_min=3, tol=1.2):
    """The longest evenly spaced subsequence of positions."""
    p = sorted(pos)
    best = []
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            s = p[j] - p[i]
            if s < 8:
                continue
            m = [p[i], p[j]]
            while True:
                near = [x for x in p if abs(x - (m[-1] + s)) <= tol]
                if not near:
                    break
                m.append(min(near, key=lambda x: abs(x - (m[-1] + s))))
            if len(m) > len(best):
                best = m
    return best if len(best) >= n_min else []


class Axis:
    """u = a + b * pixel; u is the value, or log10 of it on a log axis."""

    def __init__(self, marks, scale="linear"):
        P = np.array([m[0] for m in marks], float)
        U = np.array([m[1] for m in marks], float)
        self.b, self.a = np.polyfit(P, U, 1)
        self.misfit = float(np.max(np.abs(P - (U - self.a) / self.b)))
        self.n = len(marks)
        self.scale = scale

    def u(self, p):
        return self.a + self.b * p

    def value(self, p):
        u = self.u(p)
        return 10.0 ** u if self.scale == "log10" else u

    def pixel(self, v):
        u = math.log10(v) if self.scale == "log10" else v
        return (u - self.a) / self.b


def tick_axis(tick_pos, first_u, step_u, extra=(), scale="linear"):
    """Evenly spaced ticks numbered from the first one (label first_u) in steps of step_u;
    `extra` are further (pixel, u) marks such as a labelled frame edge."""
    t = regular(tick_pos)
    marks = [(p, first_u + k * step_u) for k, p in enumerate(t)] + list(extra)
    return Axis(marks, scale)


def major(pos, p0, p1, u0, u1, step, tol=0.06):
    """(pixel, u) for the tick positions that fall within `tol` steps of a labelled value
    u0 + k step between two labelled frame edges (p0 at u0, p1 at u1); strokes between
    (minor ticks, curves crossing the band) are left out."""
    out = []
    for p in pos:
        k = (u0 + (p - p0) * (u1 - u0) / (p1 - p0) - u0) / step
        if abs(k - round(k)) <= tol and min(abs(p - p0), abs(p - p1)) > 4:
            out.append((p, u0 + round(k) * step))
    return out


def interior(pos, fr, edge_lo, edge_hi, margin=4):
    """Tick positions clear of the two frame edges."""
    return [p for p in pos if fr[edge_lo] + margin < p < fr[edge_hi] - margin]


def window_groups(mask, c, half, r0, r1, min_gap=4):
    """Mask pixels in columns c-half..c+half and rows r0..r1, grouped by row into curves
    separated by at least `min_gap` empty rows. Each group: list of (col, row)."""
    pts = [(cc, r) for cc in range(c - half, c + half + 1) for r in range(r0, r1) if mask[r, cc]]
    pts.sort(key=lambda q: q[1])
    groups = []
    for q in pts:
        if groups and q[1] - groups[-1][-1][1] < min_gap:
            groups[-1].append(q)
        else:
            groups.append([q])
    return groups


def group_reading(xax, yax, x, c, grp, note):
    """A reading from one group of curve pixels around column c: a straight-line fit of
    row on column, evaluated at c; the interval covers the half-thickness of the line,
    the fit scatter, the calibration misfits and the x misfit times the slope."""
    cs = np.array([q[0] for q in grp], float)
    rs = np.array([q[1] for q in grp], float)
    if len(set(cs)) >= 3:
        slope, icpt = np.polyfit(cs, rs, 1)
    else:
        slope, icpt = 0.0, rs.mean()
    cen = float(icpt + slope * c)
    resid = rs - (icpt + slope * cs)
    halfw = float(np.max(np.abs(resid))) if len(resid) else 1.0
    err = max(halfw, 1.0) + max(yax.misfit, 0.5) + abs(slope) * max(xax.misfit, 0.5)
    return result_err(xax, yax, x, c, cen, err, f"{len(grp)} px in the window, slope {slope:.2f}; {note}")


def result_err(xax, yax, x, c, cen, err, note):
    f = (lambda q: 10.0 ** q) if yax.scale == "log10" else (lambda q: q)
    y, a, b = f(yax.u(cen)), f(yax.u(cen - err)), f(yax.u(cen + err))
    return {"x": x, "y": y, "lo": min(a, b), "hi": max(a, b), "px": [float(c), float(cen)],
            "px_lo": float(cen - err), "px_hi": float(cen + err),
            "note": f"x {xax.n} marks misfit {xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px; {note}"}


def column_centre(mask, c, r_guess, r0, r1, reach):
    """Weighted centre and extent of the mask run nearest r_guess in column c, within reach."""
    col = mask[r0:r1, c]
    best = None
    for a, b in _runs(col):
        cen = r0 + (a + b) / 2.0
        if abs(cen - r_guess) <= reach + (b - a) / 2.0:
            if best is None or abs(cen - r_guess) < abs(best[0] - r_guess):
                best = (cen, r0 + a, r0 + b)
    return best


def result(xax, yax, x, c, cen, top, bot, extra, note):
    """A reading at column c, row centre cen, with a 95% interval from the run extent
    (half a pixel beyond it), the calibration misfits and `extra` px."""
    err_hi = (cen - top) + 0.5 + max(yax.misfit, 0.5) + extra
    err_lo = (bot - cen) + 0.5 + max(yax.misfit, 0.5) + extra
    f = (lambda q: 10.0 ** q) if yax.scale == "log10" else (lambda q: q)
    y, hi, lo = f(yax.u(cen)), f(yax.u(cen - err_hi)), f(yax.u(cen + err_lo))
    if lo > hi:
        lo, hi = hi, lo
    return {"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(c), float(cen)],
            "px_lo": float(cen - err_hi), "px_hi": float(cen + err_lo),
            "note": f"x {xax.n} marks misfit {xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px; {note}"}
