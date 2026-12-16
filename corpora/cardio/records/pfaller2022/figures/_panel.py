"""Shared reading code for the matplotlib waveform panels of Figs. 8-12 (PDF pp. 15-17).

Each panel is a framed matplotlib axes with light grey grid lines and three curves told apart by
colour (legend of each figure): 3D solid blue (C0), 1D dash-dot orange (C1), 0D dashed red. Figs.
8-10 and 12 are embedded raster images (blurred lines); Fig. 11 is vector art.

Calibration, all from the image: the frame is the longest dark rows and columns of the crop; the
tick marks are the short dark runs standing outward from the frame, below the bottom edge (x) and to
the left of the left edge (y). Rows of a figure share their y axis and columns share their x axis
(matplotlib sharey/sharex), so the labels are printed only on the leftmost panel of a row and the
bottom panel of a column; the ticks of every panel sit at the same values. The ticks found are matched
in order (left to right, top to bottom) to the printed labels given in the panel's spec and fitted by
a straight line; the largest tick misfit (px) is added to every interval.

Curves: pixels are classed by hue with saturation > 0.4 and value > 0.3 (grey grid, black frame and
white paper are unsaturated): blue 180-235 deg, orange 18-45 deg, red below 10 or above 345 deg.
Antialiased blends of two curve colours fall between these bands and are left out. The legend lies
outside every frame of Figs. 8-12. (Fig. 1 passes its own bands, pure red and pure blue, and its
legend lies inside the frame, far from the curves where it overlaps their columns; the run nearest
the previous column's centre keeps the trace on the curve.) Within the frame, each column's runs of the chosen colour are taken; several
runs closer than a line width are joined; otherwise the run nearest the previous column's centre is
kept. The line width w is the 30th percentile of run lengths.

At an x position, the column's state is
  line:   the colour is there; flat (run <= 1.5 w + 4 px): centre +- 2 px; steep: the run less half
          a line width at each end, +- 2 px;
  hidden: the colour is absent but other curve ink lies within a line width of the straight line
          joining the nearest columns where it is present on either side (at most 15% of the frame
          width apart): the curve lies under that ink; the value is the interpolation clipped into
          the covering run, and the interval is the whole covering run +- 2 px;
  gap:    the colour is absent and the paper is blank there (a gap of a dash pattern): the
          interpolation, +- half the difference of its two ends + 3 px;
  edge:   within 3 line widths beyond the first or last column of the curve (the line runs under
          the frame or its end cap): the end column's centre, +- the local slope times the distance
          + 2 px + w/5;
and unreadable otherwise (the curve does not reach that x, or a gap longer than 15% of the frame).
A flat line's centre is given +- (2 px + w/5): the panels of Figs. 8-10 and 12 are raster images
whose own pixels, magnified, are about a fifth of the line width.
Every interval is widened by the y calibration misfit + 1 px, and the x misfit is reported.
"""

import numpy as np

BANDS = {"3D": [(180, 235)], "1D": [(18, 45)], "0D": [(0, 10), (345, 360)]}


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    r = _runs(v)
    return max(r, key=lambda x: x[1] - x[0]) if r else (0, 0)


def hsv(image):
    rgb = image[..., :3].astype(float) / 255.0
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    v = mx
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0.0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    d = np.maximum(mx - mn, 1e-9)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60.0
    return h, s, v


def frame(dark):
    H, W = dark.shape
    rl = np.array([(lambda r: r[1] - r[0])(_longest(dark[i])) for i in range(H)])
    cl = np.array([(lambda r: r[1] - r[0])(_longest(dark[:, j])) for j in range(W)])
    rows = np.flatnonzero(rl > 0.7 * rl.max())
    cols = np.flatnonzero(cl > 0.7 * cl.max())
    top = rows[rows < rows.min() + 40]
    bot = rows[rows > rows.max() - 40]
    lef = cols[cols < cols.min() + 40]
    rig = cols[cols > cols.max() - 40]
    return {"top": int(top.max()) + 1, "bottom": int(bot.min()), "left": int(lef.max()) + 1,
            "right": int(rig.min()), "bottom_out": int(bot.max()) + 1, "left_out": int(lef.min())}


def _groups(lengths, lo):
    pos = [i for i, n in enumerate(lengths) if n >= lo]
    groups, cur = [], []
    for p in pos + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= 40:
                groups.append((cur[0] + cur[-1]) / 2.0)
            cur = []
        if p is not None:
            cur.append(p)
    return groups


def ticks(dark, fr, lo=25):
    H, W = dark.shape
    b0, l0 = fr["bottom_out"], fr["left_out"]
    c_lo, c_hi = max(l0 - 10, 0), min(fr["right"] + 40, W)
    xl = []
    for c in range(c_lo, c_hi):
        n = 0
        while b0 + n < H and dark[b0 + n, c]:
            n += 1
        xl.append(n)
    yl = []
    for r in range(0, min(fr["bottom_out"] + 10, H)):
        n = 0
        while l0 - 1 - n >= 0 and dark[r, l0 - 1 - n]:
            n += 1
        yl.append(n)
    xt = [c_lo + p for p in _groups(xl, lo)]
    yt = _groups(yl, lo)
    return xt, yt


def _fit(pix, labels, what):
    if len(pix) != len(labels):
        raise ValueError(f"{what}: found {len(pix)} ticks at {[round(p) for p in pix]}, expected {len(labels)} for {labels}")
    p, v = np.array(pix, float), np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis


def masks(image, curve, table=None):
    h, s, v = hsv(image)
    sat = (s > 0.4) & (v > 0.3)
    out = {}
    for k, bands in (table or BANDS).items():
        m = np.zeros(h.shape, bool)
        for lo, hi in bands:
            m |= (h >= lo) & (h < hi)
        out[k] = m & sat
    ink = np.zeros(h.shape, bool)
    for k in out:
        ink |= out[k]
    return out[curve], ink


def trace(mask, fr):
    t, b = fr["top"] + 3, fr["bottom"] - 3
    allr = []
    per = {}
    for c in range(fr["left"] + 3, fr["right"] - 3):
        rs = [(t + a, t + e) for a, e in _runs(mask[t:b, c]) if e - a >= 3]
        if rs:
            per[c] = rs
            allr += [e - a for a, e in rs]
    if not allr:
        return {}, 0.0
    w = float(np.percentile(allr, 30))
    out = {}
    prev = None
    for c in sorted(per):
        rs = per[c]
        joined = [list(rs[0])]
        for a, e in rs[1:]:
            if a - joined[-1][1] < w:
                joined[-1][1] = e
            else:
                joined.append([a, e])
        if len(joined) == 1 or prev is None:
            run = max(joined, key=lambda r: r[1] - r[0])
        else:
            run = min(joined, key=lambda r: abs((r[0] + r[1]) / 2.0 - prev))
        out[c] = (run[0], run[1])
        prev = (run[0] + run[1]) / 2.0
    return out, w


def read_spec(image, at, spec):
    g = image[..., :3].astype(float).mean(axis=2)
    dark = g < 110
    fr = frame(dark)
    xt, yt = ticks(dark, fr, spec.get("tick_min", 25))
    xa, xb, xm = _fit(xt, spec["x"], "x axis")
    ya, yb, ym = _fit(yt, spec["y"], "y axis")
    mask, ink = masks(image, spec["curve"], spec.get("bands"))
    tr, w = trace(mask, fr)
    cols = np.array(sorted(tr))
    maxgap = 0.15 * (fr["right"] - fr["left"])
    out = []
    for x in at:
        c = int(round((x - xa) / xb))
        note = f"x misfit {xm:.1f} px, y misfit {ym:.1f} px, line width {w:.0f} px"
        if c in tr:
            a, e = tr[c]
            e = e - 1
            if e - a <= 1.5 * w + 4:
                yc = (a + e) / 2.0
                lo, hi = yc - 2.0 - w / 5.0, yc + 2.0 + w / 5.0
            else:
                lo, hi = a + w / 2.0 - 2.0, e - w / 2.0 + 2.0
                if hi < lo:
                    lo = hi = (a + e) / 2.0
                yc = (lo + hi) / 2.0
            state = "line"
        else:
            if len(cols) == 0:
                out.append({"x": x, "y": None, "note": "curve colour not found"})
                continue
            i = np.searchsorted(cols, c)
            if i == 0 or i == len(cols):
                end = int(cols[0]) if i == 0 else int(cols[-1])
                if abs(c - end) > 3 * w:
                    out.append({"x": x, "y": None, "note": "outside the traced columns"})
                    continue
                # at the frame edge, where the line runs under the frame: the end column's centre,
                # widened by the local slope over the distance
                near = [k for k in cols if abs(k - end) <= 3 * w]
                ys = [sum(tr[k]) / 2.0 - 0.5 for k in near]
                slope = abs(np.polyfit(near, ys, 1)[0]) if len(near) >= 3 else 1.0
                yc = sum(tr[end]) / 2.0 - 0.5
                d = slope * abs(c - end) + 2.0 + w / 5.0
                lo, hi = yc - d, yc + d
                pad = ym + 1.0
                v1, v2 = ya + yb * (lo - pad), ya + yb * (hi + pad)
                out.append({"x": x, "y": float(ya + yb * yc), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                            "px": [float(c), float(yc)], "px_lo": float(lo - pad), "px_hi": float(hi + pad),
                            "note": f"edge: {abs(c - end)} columns beyond the last column of the curve; {note}"})
                continue
            cl, cr = int(cols[i - 1]), int(cols[i])
            if cr - cl > maxgap:
                out.append({"x": x, "y": None, "note": f"curve absent over {cr - cl} columns"})
                continue
            yl, yr = sum(tr[cl]) / 2.0 - 0.5, sum(tr[cr]) / 2.0 - 0.5
            pred = yl + (yr - yl) * (c - cl) / (cr - cl)
            half = abs(yr - yl) / 2.0
            near = [(a, e - 1) for a, e in _runs(ink[:, c]) if a - w <= pred <= e - 1 + w]
            if near:
                a, e = min(near, key=lambda r: abs((r[0] + r[1]) / 2.0 - pred))
                lo, hi = a - 2.0, e + 2.0
                hid = min(max(pred, a), e)
                state = "hidden"
            else:
                lo, hi = pred - half - 3.0, pred + half + 3.0
                state = "gap"
            yc = hid if state == "hidden" else pred
        pad = ym + 1.0
        lo, hi = lo - pad, hi + pad
        val = ya + yb * yc
        v1, v2 = ya + yb * lo, ya + yb * hi
        out.append({"x": x, "y": float(val), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                    "px": [float(c), float(yc)], "px_lo": float(lo), "px_hi": float(hi),
                    "note": f"{state}; {note}"})
    return out
