"""Shared reading code for the sens2020 figures (Mathematica plots: gray axes that cross, tick
marks on the axis lines, longer major ticks under the printed labels, coloured curves).

Everything is found in the rendered crop:
  axes:   the longest gray horizontal and vertical lines;
  ticks:  short gray strokes standing on an axis line; the longer ones are the major ticks,
          which carry the printed labels; the caller gives only the label of the first major
          tick it matched and the label step;
  curves: pixels of one colour, followed column by column (or row by row) from a start point.
"""
import math

import numpy as np


def rgb(img):
    return img[..., :3].astype(float)


def gray_mask(img, lo=0.0, hi=170.0):
    a = rgb(img)
    g = a.mean(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    return (g >= lo) & (g < hi) & (sat < 30)


def color_mask(img, color, tol=70.0):
    """Pixels within `tol` (RGB distance) of `color`; 'black' means dark and unsaturated."""
    a = rgb(img)
    if color == "black":
        return (a.mean(axis=2) < 70) & ((a.max(axis=2) - a.min(axis=2)) < 40)
    c = np.array(color, float)
    return np.sqrt(((a - c) ** 2).sum(axis=2)) < tol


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


def axis_line(img, orient, hi=170.0, region=None):
    """The axis line: rows ('x') or columns ('y') whose longest gray run is the longest.
    `region` = (r0, r1, c0, c1) limits the search. Returns (first, last) index of the line."""
    m = gray_mask(img, 40.0, hi)
    r0, r1, c0, c1 = region or (0, m.shape[0], 0, m.shape[1])
    sub = m[r0:r1, c0:c1]
    if orient == "x":
        L = np.array([_longest(sub[i]) for i in range(sub.shape[0])])
        off = r0
    else:
        L = np.array([_longest(sub[:, j]) for j in range(sub.shape[1])])
        off = c0
    best = L.max()
    idx = [i for i in range(len(L)) if L[i] >= 0.9 * best]
    g = max(_groups(idx), key=len)
    return off + g[0], off + g[-1]


def tick_strokes(img, orient, line, span=None, max_len=90, hi=170.0):
    """Short gray strokes standing on the axis line, on either side: (centre, length, side)."""
    m = gray_mask(img, 40.0, hi)
    a0, a1 = line
    if orient == "x":
        n = m.shape[1]
        rng = range(*(span or (0, n)))
        lens = []
        for c in rng:
            up = 0
            while a0 - 1 - up >= 0 and m[a0 - 1 - up, c] and up <= max_len:
                up += 1
            dn = 0
            while a1 + 1 + dn < m.shape[0] and m[a1 + 1 + dn, c] and dn <= max_len:
                dn += 1
            lens.append((c, up, dn))
    else:
        n = m.shape[0]
        rng = range(*(span or (0, n)))
        lens = []
        for r in rng:
            lf = 0
            while a0 - 1 - lf >= 0 and m[r, a0 - 1 - lf] and lf <= max_len:
                lf += 1
            rt = 0
            while a1 + 1 + rt < m.shape[1] and m[r, a1 + 1 + rt] and rt <= max_len:
                rt += 1
            lens.append((r, lf, rt))
    out = []
    for side in (1, 2):
        on = [q[0] for q in lens if 6 <= q[side] <= max_len]
        dl = {q[0]: q[side] for q in lens}
        for g in _groups(on):
            if len(g) <= 8:
                out.append(((g[0] + g[-1]) / 2.0 + 0.5, max(dl[k] for k in g), side))
    return out


def regular(pos, tol=2.5, min_step=40):
    p = sorted(pos)
    best = []
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            s = p[j] - p[i]
            if s < min_step:
                continue
            m = [p[i], p[j]]
            while True:
                near = [x for x in p if abs(x - (m[-1] + s)) <= tol]
                if not near:
                    break
                m.append(min(near, key=lambda x: abs(x - (m[-1] + s))))
            while True:
                near = [x for x in p if abs(x - (m[0] - s)) <= tol]
                if not near:
                    break
                m.insert(0, min(near, key=lambda x: abs(x - (m[0] - s))))
            if len(m) > len(best) or (len(m) == len(best) and m[1] - m[0] > best[1] - best[0]):
                best = m
    return best


class Axis:
    """value = a + b * pixel (linear) or log10(value) = a + b * pixel (log10)."""

    def __init__(self, marks, scale="linear"):
        self.scale = scale
        P = np.array([m[0] for m in marks], float)
        U = np.array([m[1] for m in marks], float)
        self.b, self.a = np.polyfit(P, U, 1)
        self.misfit = float(np.max(np.abs(P - (U - self.a) / self.b)))
        self.n = len(marks)
        self.marks = marks

    def u(self, p):
        return self.a + self.b * p

    def value(self, p):
        u = self.u(p)
        return 10.0 ** u if self.scale == "log10" else u

    def pixel(self, v):
        u = math.log10(v) if self.scale == "log10" else v
        return (u - self.a) / self.b


def calibrate(img, orient, first, step, line=None, span=None, major_min=None, region=None,
              max_len=90, side=None, hi=170.0, major=None, extra=(), skip=0):
    """Calibrate an axis from its major ticks. `first` is the printed label of the first major
    tick (lowest pixel index for 'x', i.e. leftmost; for 'y' the TOPMOST) and `step` the change of
    label from one major tick to the next in increasing pixel index (negative for 'y').
    Major ticks are the strokes at least `major_min` long (default: the midpoint between the
    shortest and longest strokes)."""
    line = line or axis_line(img, orient, hi=hi, region=region)
    st = tick_strokes(img, orient, line, span, max_len=max_len, hi=hi)
    if side is not None:
        st = [s for s in st if s[2] == side]
    L = np.array([s[1] for s in st])
    if major is not None:
        keep = [s[0] for s in st if major[0] <= s[1] <= major[1]]
    elif major_min is not None:
        keep = [s[0] for s in st if s[1] >= major_min]
    else:
        # minor ticks: the commonest length; major ticks: 1.25-2.5 times as long (a much longer
        # stroke is the other axis line or a curve standing on the axis)
        vals, counts = np.unique(L, return_counts=True)
        minor = float(vals[np.argmax(counts)])
        keep = [s[0] for s in st if 1.25 * minor <= s[1] <= 2.5 * minor]
    maj = regular(keep)[skip:]
    marks = [(p, first + k * step) for k, p in enumerate(maj)]
    marks += [(p if not isinstance(p, str) else _crossing(img, orient, p, hi), u) for p, u in extra]
    return Axis(marks), line, maj


def _crossing(img, orient, what, hi):
    """'other_axis': the centre of the other axis line (where the axes cross)."""
    other = axis_line(img, "y" if orient == "x" else "x", hi=hi)
    return (other[0] + other[1]) / 2.0 + 0.5


def column_runs(m, c, r0, r1):
    col = m[int(r0):int(r1), int(c)]
    idx = np.nonzero(col)[0]
    return [(r0 + (g[0] + g[-1]) / 2.0 + 0.5, (g[-1] - g[0] + 1) / 2.0) for g in _groups(list(idx))]


def trace(m, c0, r0, cmin, cmax, rmin, rmax, max_gap=150):
    """Follow a curve in mask m from near (c0, r0) column by column both ways; at each column
    take the run nearest the position the recent slope predicts. Returns col -> (centre, half, ambiguous)."""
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
                    if best[1] > 1.3 * exp:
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


def at_column(path, c, window=8, deg=1):
    cs = sorted(k for k in path if abs(k - c) <= window)
    if len(cs) < 3:
        return None
    near = [k for k in cs if abs(k - c) <= (1.5 if window <= 8 else window / 2.0)]
    if not near:
        return None
    k = min(near, key=lambda k: abs(k - c))
    cen, half, amb = path[k]
    # columns through the end of a dash (or a gap) hold a cut, shorter run whose centre is off the
    # line: fit the centre line through the full-height runs of the window only
    halves = np.array([path[q][1] for q in cs])
    med = float(np.median(halves))
    keep = [q for q in cs if 0.75 * med <= path[q][1] <= 1.25 * med and not path[q][2]]
    if len(keep) < 3:
        keep = cs
    xs = np.array(keep, float)
    ys = np.array([path[q][0] for q in keep])
    p = np.polyfit(xs - c, ys, deg if len(keep) > deg + 2 else 1)
    cen = float(p[-1])
    slope = float(p[-2])
    half = med
    amb = amb or any(path[q][2] for q in near)
    return cen, half, amb, slope


def point(xax, yax, x, path, note="", y_scale="linear", window=8, deg=1):
    c = xax.pixel(x)
    got = at_column(path, c - 0.5, window, deg)      # column k covers pixels [k, k + 1), centre k + 0.5
    base = f"x {xax.n} major ticks misfit {xax.misfit:.2f} px; y {yax.n} major ticks misfit {yax.misfit:.2f} px"
    if note:
        base += "; " + note
    if got is None:
        return {"x": x, "y": None, "note": "curve not found at this x; " + base}
    cen, half, amb, slope = got
    err = max(1.0, 0.5 * half) + max(yax.misfit, 0.5) + abs(slope) * max(xax.misfit, 0.5)
    if amb:
        err = max(err, half)
        base = "curve merges with another line here: interval spans the merged run; " + base
    y, ylo, yhi = yax.u(cen), yax.u(cen + err), yax.u(cen - err)
    ylo, yhi = min(ylo, yhi), max(ylo, yhi)
    return {"x": x, "y": float(y), "lo": float(ylo), "hi": float(yhi), "px": [float(c), float(cen)],
            "px_lo": float(cen - err), "px_hi": float(cen + err), "note": base}


def read_curve(img, at, xax, yax, mask, start, box, note="", window=8, deg=1):
    """Read the curve of `mask` through the point nearest `start` = (x value, y value) at the x
    values `at`. `box` = (cmin, cmax, rmin, rmax) in pixels limits the trace."""
    starts = start if isinstance(start, list) else [start]
    cmin, cmax, rmin, rmax = box
    paths = []
    for sx, sy in starts:
        c0 = int(round(xax.pixel(sx)))
        paths.append((sx, trace(mask, c0, yax.pixel(sy), cmin, cmax, rmin, rmax)))
    # several starts: each x is read on the trace started nearest to it (a trace may stray onto
    # an arrow or a label far from its start)
    return [point(xax, yax, float(x), min(paths, key=lambda p: abs(p[0] - float(x)))[1], note, window=window, deg=deg)
            for x in at]


def y_from_xaxis(image, xl, step, major, region=None):
    """A y axis whose 0 tick is hidden under the x axis line: every major tick on the right of the
    y axis line is numbered by whole spacings from the x axis line (value 0), `step` per spacing
    (the label of the first tick above the x axis)."""
    yl = axis_line(image, "y", region=region)
    st = [s[0] for s in tick_strokes(image, "y", yl) if major[0] <= s[1] <= major[1] and s[2] == 2]
    x0 = (xl[0] + xl[1]) / 2.0 + 0.5
    sp = float(np.min(np.diff(sorted(st))))
    marks = [(p, -step * round((p - x0) / sp)) for p in st] + [(x0, 0.0)]
    return Axis(marks), yl


def dots(image, xax, yax, yl, rad=9, sign=0, box=None):
    """Black dots: the black mask eroded by a disc of radius `rad` (wider than the joining line),
    round cores of about the typical size; sign = +1 / -1 keeps only dots above / below y = 0."""
    from scipy import ndimage
    m = color_mask(image, "black")
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
    core = ndimage.binary_erosion(m, structure=(xx * xx + yy * yy) <= rad * rad)
    bx = box or (yl[1] + 20, image.shape[1], 0, image.shape[0])
    bl = [b for b in blobs(core, 20, 10 ** 6, box=bx) if 0.7 <= b[3] / b[4] <= 1.4]
    typical = float(np.median([b[2] for b in bl]))
    out = []
    for b in bl:
        if not (0.75 * typical <= b[2] <= 1.6 * typical):   # smaller: a dot cut by the axis or a neighbour
            continue
        p = marker_point(xax, yax, b, f"dot core after erosion by a disc of radius {rad} px")
        if sign and p["y"] * sign <= 0:
            continue
        out.append(p)
    return sorted(out, key=lambda q: q["x"])


def blobs(mask, min_area, max_area, box=None):
    """Connected blobs of the mask within the area limits: (col, row, area, half-width, half-height)."""
    from scipy import ndimage
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        a = len(rr)
        if not (min_area <= a <= max_area):
            continue
        r = rr.mean() + sl[0].start + 0.5
        c = cc.mean() + sl[1].start + 0.5
        if box and not (box[0] <= c <= box[1] and box[2] <= r <= box[3]):
            continue
        out.append((c, r, a, (cc.max() - cc.min() + 1) / 2.0, (rr.max() - rr.min() + 1) / 2.0))
    return sorted(out)


def marker_point(xax, yax, b, note=""):
    c, r, a, hw, hh = b
    err = 1.0 + max(yax.misfit, 0.5)
    y, ylo, yhi = yax.u(r), yax.u(r + err), yax.u(r - err)
    return {"x": float(xax.u(c)), "y": float(y), "lo": float(min(ylo, yhi)), "hi": float(max(ylo, yhi)),
            "px": [float(c), float(r)], "px_lo": float(r - err), "px_hi": float(r + err),
            "note": (f"marker centroid ({a} px); x {xax.n} major ticks misfit {xax.misfit:.2f} px; "
                     f"y {yax.n} major ticks misfit {yax.misfit:.2f} px" + (f"; {note}" if note else ""))}
