"""Shared reading code for the novikova2013 figures.

The figures are vector plots with open axes (no frame): an x axis line with tick marks
pointing into the plot, a y axis line with ticks pointing into the plot, and labels at some
of the ticks. Everything here is found in the rendered crop:
  axes:   the longest dark horizontal line (x axis) and vertical line (y axis);
  ticks:  short dark strokes standing on an axis line, on the plot side; the labelled
          (major) ones are the longest;
  curves: runs of a colour mask in a column, followed column by column from a seed (`trace`).
The caller (one small file per reading) gives only the printed labels it matched to the
major ticks, and a rule saying which curve or points it reads.
"""
import math

import numpy as np
from scipy import ndimage


def gray(img):
    return img.astype(float).mean(axis=2)


def dark(img, thr=110.0):
    """Black ink: dark and not coloured."""
    im = img.astype(float)
    sat = im.max(axis=2) - im.min(axis=2)
    return (gray(img) < thr) & (sat < 60)


def colour(img, rgb, tol=60.0):
    im = img.astype(float)
    return np.sqrt(((im - np.array(rgb, float)) ** 2).sum(axis=2)) < tol


def mid_gray(img, lo=110.0, hi=200.0):
    """Grey ink (the shaded curves of Fig. 2): unsaturated, between black and paper."""
    im = img.astype(float)
    g = gray(img)
    sat = im.max(axis=2) - im.min(axis=2)
    return (g > lo) & (g < hi) & (sat < 30)


def blue(img):
    """Blue ink (the simulation points of Fig. 2): blue well above red and green."""
    im = img.astype(float)
    return (im[:, :, 2] - im[:, :, 0] > 60) & (im[:, :, 2] - im[:, :, 1] > 30)


def magenta(img):
    """Magenta ink (the simulation points of Fig. 5): red and blue well above green."""
    im = img.astype(float)
    return (im[:, :, 0] - im[:, :, 1] > 70) & (im[:, :, 2] - im[:, :, 1] > 40)


def groups(idx):
    gs, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            gs.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        gs.append(cur)
    return gs


def _longest_run(v):
    best, run, end = 0, 0, -1
    for i, x in enumerate(v):
        run = run + 1 if x else 0
        if run > best:
            best, end = run, i
    return best, end - best + 1, end


def axis_lines(d):
    """(x axis rows [top, bottom], its column extent, y axis cols [left, right], its row extent).
    A line drawn a pixel off true (anti-aliased in alternating columns) is still found: each
    row and column is taken together with its neighbour."""
    dv = d.copy()
    dv[1:, :] |= d[:-1, :]
    dh = d.copy()
    dh[:, 1:] |= d[:, :-1]
    rowlen = [_longest_run(dv[r])[0] for r in range(d.shape[0])]
    collen = [_longest_run(dh[:, c])[0] for c in range(d.shape[1])]
    d_rows, d_cols = dv, dh
    rmax, cmax = max(rowlen), max(collen)
    xr = [r for r in range(d.shape[0]) if rowlen[r] >= 0.9 * rmax]
    yc = [c for c in range(d.shape[1]) if collen[c] >= 0.9 * cmax]
    xr = max(groups(xr), key=len)
    yc = max(groups(yc), key=len)
    _, c0, c1 = _longest_run(d_rows[xr[len(xr) // 2]])
    _, r0, r1 = _longest_run(d_cols[:, yc[len(yc) // 2]])
    xr = [xr[0] - 1, xr[-1]]
    yc = [yc[0] - 1, yc[-1]]
    return dict(xrow=(xr[0], xr[-1]), xext=(c0, c1), ycol=(yc[0], yc[-1]), yext=(r0, r1))


def _stroke_len(v, start, step, limit):
    n, i = 0, start
    while 0 <= i < len(v) and v[i] and n < limit:
        n += 1
        i += step
    return n


def ticks(d, ax, which, limit=80):
    """Tick marks on an axis: list of (centre pixel along the axis, length in px).
    A tick is a short stroke standing on the axis line on either side."""
    out = []
    if which == "x":
        r0, r1 = ax["xrow"]
        c0, c1 = ax["xext"]
        lens = []
        for c in range(c0, c1 + 1):
            up = _stroke_len(d[:, c], r0 - 1, -1, limit)
            dn = _stroke_len(d[:, c], r1 + 1, +1, limit)
            lens.append(max(up, dn))
        base = c0
    else:
        c0, c1 = ax["ycol"]
        r0, r1 = ax["yext"]
        lens = []
        for r in range(r0, r1 + 1):
            rt = _stroke_len(d[r], c1 + 1, +1, limit)
            lf = _stroke_len(d[r], c0 - 1, -1, limit)
            lens.append(max(rt, lf))
        base = r0
    lens = np.array(lens)
    on = np.nonzero(lens >= 3)[0]
    other = ax["ycol"] if which == "x" else ax["xrow"]     # the crossing axis line is not a tick
    for g in groups(list(on)):
        if len(g) <= 12:
            p = base + (g[0] + g[-1]) / 2.0 + 0.5
            if other[0] - 6 <= p <= other[1] + 7:
                continue
            out.append((p, int(lens[g].max())))
    return out


def regular(pos, tol=3.0, min_gap=20.0):
    """The longest evenly spaced subsequence of positions."""
    p = sorted(pos)
    best = []
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            s = p[j] - p[i]
            if s < min_gap:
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
    """u = a + b * pixel; u is the value (linear) or log10 of it (log10)."""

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


def calibrate(d, ax, which, first_u, step_u, scale="linear", skip=0, all_ticks=False):
    """Axis from its major ticks: ticks clearly longer (1.4x) than the commonest (minor)
    tick length, evenly spaced (strokes of curves crossing the axis fall off the grid); the
    first major tick (leftmost for x, lowest for y), after skipping `skip` of them, has
    u = first_u and each next one adds step_u. With `all_ticks`, every tick is used."""
    t = ticks(d, ax, which)
    if not t:
        raise ValueError("no ticks found")
    if all_ticks:
        major = regular([p for p, L in t])
    else:
        vals, counts = np.unique([L for _, L in t], return_counts=True)
        minor = float(vals[np.argmax(counts)])
        major = regular([p for p, L in t if L >= 1.4 * minor])
    if which == "y":
        major = sorted(major, reverse=True)      # lowest on the page first
    major = major[skip:]
    marks = [(p, first_u + k * step_u) for k, p in enumerate(major)]
    return Axis(marks, scale), t


def column_runs(m, c, r0, r1):
    col = m[int(r0):int(r1), int(c)]
    idx = np.nonzero(col)[0]
    return [(r0 + (g[0] + g[-1]) / 2.0 + 0.5, (g[-1] - g[0] + 1) / 2.0) for g in groups(list(idx))]


def trace(m, c0, r0, cmin, cmax, rmin, rmax, max_gap=40):
    """Follow a curve from (c0, r0) column by column both ways; in each column take the run
    nearest the position the recent slope predicts. Runs much thicker than the line are
    crossings or markers: the prediction is kept and the column marked ambiguous.
    Returns column -> (centre, half, ambiguous)."""
    runs = column_runs(m, c0, rmin, rmax)
    if not runs:
        return {}
    start = min(runs, key=lambda r: abs(r[0] - r0))
    typ = max(start[1], 1.0)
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
                pred = float(icpt + slope * c)
            else:
                slope, pred = 0.0, hist[-1][1]
            rs = column_runs(m, c, rmin, rmax)
            if rs:
                best = min(rs, key=lambda r: abs(r[0] - pred))
                reach = 3 * typ + abs(slope) * (gap + 1) + 6
                if abs(best[0] - pred) <= reach + best[1]:
                    exp = typ * math.sqrt(1 + slope * slope) + 3
                    if best[1] > 1.5 * exp:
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


def at_column(path, c, window=12):
    """Centre, half, ambiguity, slope of a traced path at column c; across a gap (a dashed
    line or a marker hiding the curve) the centre is interpolated from both sides."""
    cs = sorted(path)
    if not cs:
        return None
    left = [k for k in cs if k <= c]
    right = [k for k in cs if k >= c]
    if not left or not right:
        return None
    kl, kr = left[-1], right[0]
    if kr - kl > 4 * window:
        return None
    near = [k for k in cs if abs(k - c) <= window]
    xs = np.array(near, float)
    ys = np.array([path[q][0] for q in near])
    slope = float(np.polyfit(xs, ys, 1)[0]) if len(near) >= 3 else 0.0
    if kl == kr:
        cen, half, amb = path[kl]
        gap = 0
    else:
        w = (c - kl) / (kr - kl)
        cen = (1 - w) * path[kl][0] + w * path[kr][0]
        half = max(path[kl][1], path[kr][1])
        amb = path[kl][2] or path[kr][2]
        gap = kr - kl
    amb = amb or any(path[q][2] for q in near if abs(q - c) <= 1)
    return cen, half, amb, slope, gap


def point(xax, yax, x_value, path, line_px, note=""):
    c = xax.pixel(x_value)
    got = at_column(path, c)
    base = f"x {xax.n} marks misfit {xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px"
    if note:
        base += "; " + note
    if got is None:
        return {"x": x_value, "y": None, "note": "curve not traced at this x; " + base}
    cen, half, amb, slope, gap = got
    err = max(1.0, 0.5 * line_px) + max(yax.misfit, 0.5) + abs(slope) * max(xax.misfit, 0.5)
    if gap > 1:
        err += 0.1 * gap * (1 + abs(slope))
        base = f"interpolated across a {gap}-column gap; " + base
    if amb:
        err = max(err, half)
        base = "curve merged with another mark here: interval spans the merged run; " + base
    u, u1, u2 = yax.u(cen), yax.u(cen + err), yax.u(cen - err)
    f = (lambda q: 10.0 ** q) if yax.scale == "log10" else (lambda q: q)
    return {"x": x_value, "y": f(u), "lo": f(min(u1, u2)), "hi": f(max(u1, u2)), "px": [c, cen],
            "px_lo": cen - err, "px_hi": cen + err, "note": base}


def line_width(m, c0, c1, r0, r1):
    hs = []
    for c in range(int(c0), int(c1), 5):
        for _, h in column_runs(m, c, r0, r1):
            hs.append(int(round(2 * h)))
    if not hs:
        return 2.0
    vals, counts = np.unique(hs, return_counts=True)
    return float(vals[np.argmax(counts)])


def components(m, min_area=1):
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        if len(rr) < min_area:
            continue
        out.append(dict(area=len(rr), rows=rr + sl[0].start, cols=cc + sl[1].start))
    return out


def keep_large(m, min_area):
    out = np.zeros_like(m)
    for o in components(m, min_area):
        out[o["rows"], o["cols"]] = True
    return out


def blobs(m, size):
    """Solid round markers of about `size` px across: an opening with a disk of 0.6*size."""
    k = max(3, int(round(0.6 * size)))
    yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
    disk = (xx ** 2 + yy ** 2) <= k * k / 4.0
    return ndimage.binary_opening(m, structure=disk)


def marker_points(xax, yax, mmask, min_area, note=""):
    """Each marker of the mask at its centroid, with an interval of the marker's centring
    (1 px) and the calibration misfits."""
    out = []
    for o in components(mmask, min_area):
        r = o["rows"].mean() + 0.5
        c = o["cols"].mean() + 0.5
        err = 1.0 + max(yax.misfit, 0.5)
        u, u1, u2 = yax.u(r), yax.u(r + err), yax.u(r - err)
        f = (lambda q: 10.0 ** q) if yax.scale == "log10" else (lambda q: q)
        out.append({"x": float(xax.value(c)), "y": f(u), "lo": f(min(u1, u2)), "hi": f(max(u1, u2)),
                    "px": [c, r], "px_lo": r - err, "px_hi": r + err,
                    "note": (f"marker of {o['area']} px; x {xax.n} marks misfit {xax.misfit:.2f} px; "
                             f"y {yax.n} marks misfit {yax.misfit:.2f} px" + (f"; {note}" if note else "")),
                    "_rows": (int(o["rows"].min()), int(o["rows"].max()))})
    return sorted(out, key=lambda q: q["x"])


def stem_end(m, c, start, step, gap=3, band=2):
    """From row `start`, follow the vertical line through column c in direction step while
    it continues (bridging gaps of `gap` rows). Last row on it, or None."""
    ci = int(math.floor(c))
    on = m[:, max(0, ci - band):ci + band + 1].any(axis=1)
    r, last, miss = start, None, 0
    while 0 <= r < len(on) and miss <= gap:
        if on[r]:
            last, miss = r, 0
        else:
            miss += 1
        r += step
    return last
