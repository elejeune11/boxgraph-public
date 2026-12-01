"""Shared reading code for the sens2013 figures (Mathematica plots: an L-shaped pair of axes
with inner tick marks, coloured curves, filled markers).

Everything is found in the rendered crop:
  axes:   the x axis is the row holding the longest dark horizontal run, the y axis the column
          holding the longest dark vertical run (their centres over the line thickness);
  ticks:  short dark strokes standing on an axis line, inside the plot; their lengths separate
          major (labelled) ticks from minor ones;
  curves: pixels near a curve colour, followed column by column (`trace`);
  marks:  connected blobs of a colour, kept by size and squareness.
Each reading file gives only the printed tick labels it matched to the major ticks and says
which curve or which markers it reads.
"""
import math

import numpy as np
from scipy import ndimage


def gray(img):
    return img.astype(float).mean(axis=2)


def dark(img, thr=70.0):
    return gray(img) < thr


def color_mask(img, rgb, tol=60.0):
    d = img.astype(float) - np.array(rgb, float)[None, None, :]
    return np.sqrt((d * d).sum(axis=2)) < tol


def _groups(idx):
    gs, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            gs.append(cur)
            cur = []
        cur.append(i)
    if cur:
        gs.append(cur)
    return gs


def _longest(v):
    best = run = 0
    for x in v:
        run = run + 1 if x else 0
        if run > best:
            best = run
    return best


def axes(img, region=None):
    """Centre row of the x axis, centre column of the y axis, and their half thicknesses.
    `region` (r0, r1, c0, c1) limits the search to one panel of a crop."""
    d = dark(img)
    r0, r1, c0, c1 = region if region else (0, d.shape[0], 0, d.shape[1])
    sub = d[r0:r1, c0:c1]
    rl = np.array([_longest(sub[i]) for i in range(sub.shape[0])])
    cl = np.array([_longest(sub[:, j]) for j in range(sub.shape[1])])
    rows = [i for i in range(len(rl)) if rl[i] >= 0.9 * rl.max()]
    cols = [j for j in range(len(cl)) if cl[j] >= 0.9 * cl.max()]
    rg = max(_groups(rows), key=len)
    cg = max(_groups(cols), key=len)
    return dict(row=r0 + (rg[0] + rg[-1]) / 2.0 + 0.5, row_half=len(rg) / 2.0,
                row_top=r0 + rg[0], row_bot=r0 + rg[-1],
                col=c0 + (cg[0] + cg[-1]) / 2.0 + 0.5, col_half=len(cg) / 2.0,
                col_left=c0 + cg[0], col_right=c0 + cg[-1],
                xmax=c0 + int(np.nonzero(sub[rg[0]])[0].max()),
                ytop=r0 + int(np.nonzero(sub[:, cg[0]])[0].min()))


def ticks_x(img, ax, reach=60, lo=None, hi=None):
    """Tick strokes standing on the x axis, pointing up into the plot: (centre column, length).
    A stroke is a narrow group of columns whose dark run starts at the axis line."""
    d = dark(img)
    top = ax["row_top"]
    lo = int(ax["col_right"] + 4) if lo is None else lo
    hi = int(ax["xmax"]) if hi is None else hi
    lens = np.zeros(d.shape[1], int)
    for c in range(lo, hi + 1):
        n = 0
        while n < reach and d[top - 1 - n, c]:
            n += 1
        lens[c] = n
    out = []
    for g in _groups([c for c in range(lo, hi + 1) if lens[c] >= 4]):
        if len(g) <= 12:
            out.append(((g[0] + g[-1]) / 2.0 + 0.5, int(max(lens[g]))))
    return out


def ticks_y(img, ax, reach=60, lo=None, hi=None):
    """Tick strokes standing on the y axis, pointing right into the plot: (centre row, length)."""
    d = dark(img)
    right = ax["col_right"]
    lo = int(ax["ytop"]) if lo is None else lo
    hi = int(ax["row_top"] - 4) if hi is None else hi
    lens = np.zeros(d.shape[0], int)
    for r in range(lo, hi + 1):
        n = 0
        while n < reach and d[r, right + 1 + n]:
            n += 1
        lens[r] = n
    out = []
    for g in _groups([r for r in range(lo, hi + 1) if lens[r] >= 4]):
        if len(g) <= 12:
            out.append(((g[0] + g[-1]) / 2.0 + 0.5, int(max(lens[g]))))
    return out


def majors(ticks, min_len):
    return [p for p, n in ticks if n >= min_len]


class Axis:
    """value = a + b * pixel (linear), fitted to (pixel, printed label) marks."""

    def __init__(self, marks):
        P = np.array([m[0] for m in marks], float)
        U = np.array([m[1] for m in marks], float)
        self.b, self.a = np.polyfit(P, U, 1)
        self.misfit = float(np.max(np.abs(P - (U - self.a) / self.b))) if len(marks) > 2 else 0.0
        self.n = len(marks)
        self.marks = marks

    def value(self, p):
        return self.a + self.b * p

    def pixel(self, v):
        return (v - self.a) / self.b


def regular(pos, tol=3.0):
    """The longest evenly spaced subsequence of positions."""
    p = sorted(pos)
    best = []
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            s = p[j] - p[i]
            if s < 15:
                continue
            m = [p[i], p[j]]
            while True:
                want = m[-1] + s
                near = [x for x in p if abs(x - want) <= tol]
                if not near:
                    break
                m.append(min(near, key=lambda x: abs(x - want)))
            if len(m) > len(best):
                best = m
    return best


def calibrate(img, xlabels, ylabels, region=None, major_len=26, x_first=0, y_first=0):
    """Axes from the major ticks: the evenly spaced long strokes on each axis, matched in
    order to the printed labels (x left to right from the `x_first`-th major, y bottom to top
    from the `y_first`-th major). Returns (axes dict, x Axis, y Axis)."""
    ax = axes(img, region)
    xm = regular(majors(ticks_x(img, ax), major_len))
    ym = sorted(regular(majors(ticks_y(img, ax), major_len)), reverse=True)
    xmarks = list(zip(xm[x_first:x_first + len(xlabels)], xlabels))
    ymarks = list(zip(ym[y_first:y_first + len(ylabels)], ylabels))
    if len(xmarks) < len(xlabels) or len(ymarks) < len(ylabels):
        raise ValueError(f"too few major ticks: x {xm}, y {ym}")
    return ax, Axis(xmarks), Axis(ymarks)


def opened(m, radius):
    """Mask m opened with a disk: only parts wider than the disk (filled markers) remain."""
    y, x = np.mgrid[-radius:radius + 1, -radius:radius + 1]
    return ndimage.binary_opening(m, structure=(x * x + y * y) <= radius * radius)


def column_runs(m, c, r0, r1):
    col = m[int(r0):int(r1), int(c)]
    out = []
    for g in _groups(list(np.nonzero(col)[0])):
        out.append((r0 + (g[0] + g[-1]) / 2.0 + 0.5, (g[-1] - g[0] + 1) / 2.0))
    return out


def trace(m, c0, r0, cmin, cmax, rmin, rmax, max_gap=40):
    """Follow a curve in mask m from (c0, near r0), column by column both ways, taking the run
    nearest the position the recent slope predicts. Columns where the run is much thicker
    than the line (a marker or another curve on it) are marked ambiguous and take the
    prediction. Returns column -> (centre, half, ambiguous)."""
    runs = column_runs(m, c0, rmin, rmax)
    if not runs:
        return {}
    start = min(runs, key=lambda r: abs(r[0] - r0))
    typ = start[1]
    path = {c0: (start[0], start[1], False)}
    for step in (1, -1):
        hist = [(c0, start[0])]
        c, gap = c0 + step, 0
        while cmin <= c <= cmax and gap <= max_gap:
            rec = hist[-30:]
            if len(rec) > 3:
                xs = np.array([q[0] for q in rec], float)
                ys = np.array([q[1] for q in rec], float)
                slope, icpt = np.polyfit(xs, ys, 1)
                slope = float(slope)
                pred = float(icpt + slope * c)
            else:
                slope, pred = 0.0, hist[-1][1]
            rs = column_runs(m, c, rmin, rmax)
            if rs:
                best = min(rs, key=lambda r: abs(r[0] - pred))
                reach = 3 * typ + abs(slope) * (gap + 1) + 6
                if abs(best[0] - pred) <= reach + best[1]:
                    exp = typ * math.sqrt(1 + slope * slope) + 3
                    if best[1] > 1.4 * exp:
                        top, bot = best[0] - best[1], best[0] + best[1]
                        cen = min(max(pred, top + typ), bot - typ)
                        path[c] = (cen, best[1], True)
                        hist.append((c, cen))
                    else:
                        path[c] = (best[0], best[1], False)
                        hist.append((c, best[0]))
                    gap = 0
                    c += step
                    continue
            gap += 1
            c += step
    return path


def read_path(path, xax, yax, at, note="", window=10):
    """Readings of a traced curve at the x values `at`: the centre interpolated with the local
    slope; 95% interval from a quarter of the line thickness (at least 1 px), the y misfit
    (at least 0.5 px) and the x misfit times the slope; a column hidden by a marker or another
    curve widens it to the merged run."""
    out = []
    base = f"x {xax.n} marks misfit {xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px"
    for x in at:
        c = xax.pixel(x)
        cs = sorted(k for k in path if abs(k - c) <= window and not path[k][2])
        if len(cs) < 3:
            out.append({"x": x, "y": None, "note": "curve not traced cleanly here; " + base})
            continue
        xs = np.array(cs, float)
        ys = np.array([path[k][0] for k in cs])
        slope, icpt = np.polyfit(xs, ys, 1)
        cen = float(icpt + slope * c)
        half = float(np.median([path[k][1] for k in cs]))
        amb = any(path[k][2] for k in path if abs(k - c) <= 1.5)
        err = max(1.0, 0.5 * half) + max(yax.misfit, 0.5) + abs(slope) * max(xax.misfit, 0.5)
        if amb:
            err = max(err, half * 2)
        y, a, b = yax.value(cen), yax.value(cen + err), yax.value(cen - err)
        out.append({"x": x, "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
                    "px": [float(c), cen], "px_lo": cen - err, "px_hi": cen + err,
                    "note": base + (f"; {note}" if note else "")
                    + ("; a marker or crossing covers the line here" if amb else "")})
    return out


def blobs(m, region=None):
    """Connected blobs of mask m: list of dict(area, r, c (centroid), h, w, rows, cols)."""
    r0, r1, c0, c1 = region if region else (0, m.shape[0], 0, m.shape[1])
    lab, n = ndimage.label(m[r0:r1, c0:c1], structure=np.ones((3, 3)))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        rr = rr + sl[0].start + r0
        cc = cc + sl[1].start + c0
        out.append(dict(area=len(rr), r=rr.mean() + 0.5, c=cc.mean() + 0.5,
                        h=int(rr.max() - rr.min() + 1), w=int(cc.max() - cc.min() + 1),
                        rmin=int(rr.min()), rmax=int(rr.max()), cmin=int(cc.min()), cmax=int(cc.max())))
    return out


def marker_reading(b, xax, yax, note=""):
    """A marker read at its centroid; 95% interval: 1 px for the centroid plus the
    calibration misfits (at least 0.5 px each)."""
    err_y = 1.0 + max(yax.misfit, 0.5)
    err_x = 1.0 + max(xax.misfit, 0.5)
    y, a, c = yax.value(b["r"]), yax.value(b["r"] + err_y), yax.value(b["r"] - err_y)
    x = xax.value(b["c"])
    return {"x": float(x), "y": float(y), "lo": float(min(a, c)), "hi": float(max(a, c)),
            "px": [b["c"], b["r"]], "px_lo": b["r"] - err_y, "px_hi": b["r"] + err_y,
            "note": (f"marker centroid ({b['area']} px, {b['w']}x{b['h']}); x at "
                     f"{x:.3f} +- {abs(xax.b) * err_x:.3f}; x {xax.n} marks misfit {xax.misfit:.2f} px; "
                     f"y {yax.n} marks misfit {yax.misfit:.2f} px" + (f"; {note}" if note else ""))}
