"""Shared reading code for the figures of Hodgkin & Huxley (1952d).

The figures are scans of black line drawings. Everything is found in the image:

Calibration
- ink is every pixel darker than halfway between the paper and the darkest ink;
- the x axis is the lowest band of rows whose longest ink run is at least `frac` of the crop
  width (or the band nearest a row hint); the y axis is the leftmost band of columns whose
  longest run is at least `frac` of the crop height (or the band nearest a column hint);
- tick candidates are short ink runs perpendicular to an axis, starting next to its band on the
  side(s) asked for, grouped into ticks no wider than a tick line; groups that are wider (a curve
  or marker touching the axis) are dropped;
- the candidates are matched in order to the printed labels passed by the caller (left to
  right, bottom to top); where there are more candidates than labels the ordered subset whose
  straight-line fit has the smallest largest misfit is kept. The misfit (in pixels, at least
  half a pixel) widens every interval.

Markers (plotted points)
- the axis bands, everything outside the plot box and the caller's exclusion boxes (legend,
  lettering) are removed; enclosed holes are filled so an open marker becomes a solid blob; a
  morphological opening with a disk wider than the drawn lines removes curves and thin lines,
  leaving markers; connected components of marker size are points, read at their centre;
- a component's ink fraction before hole-filling tells an open marker (outline only) from a
  filled one;
- the 95% interval of a point is its half-height (the marker size; the point is its centre)
  plus the y calibration misfit; a component much larger than the typical marker (overlapping
  markers) is reported at its centre with its whole extent as interval, noted.

Curves
- markers found as above are erased (dilated by a few pixels) from the ink; the curve is
  followed column by column from a seed by boxgraph.digitize.trace, bridging the gaps left by
  erased markers; the value is the centre of the run in the column of x; its interval is the
  run half-height + 0.5 px + slope x x-misfit + y-misfit.
"""

from __future__ import annotations

import math
from itertools import combinations

import numpy as np
from scipy import ndimage as ndi

from boxgraph import digitize as D


def ink_mask(image, thr=None):
    g = image[..., :3].astype(float).mean(axis=2)
    return g < (thr if thr is not None else D.dark_threshold(g))


def _bands(flags):
    out, cur = [], []
    for i, f in enumerate(list(flags) + [False]):
        if f:
            cur.append(i)
        elif cur:
            out.append((cur[0], cur[-1]))
            cur = []
    return out


def _groups(idx, max_width):
    out, cur = [], []
    for p in list(idx) + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= max_width:
                out.append((cur[0] + cur[-1]) / 2 + 0.5)
            cur = []
        if p is not None:
            cur.append(p)
    return out


def _run_from(line, gap=3):
    k = 0
    while k < gap and k < len(line) and not line[k]:
        k += 1
    n = 0
    while k + n < len(line) and line[k + n]:
        n += 1
    return n


def _subset(cands, labels, must=None):
    """Ordered subset of candidates best fitting the labels; `must` (a candidate) is always kept."""
    c = sorted(cands)
    lab = np.array(labels, float)
    if len(c) < len(labels):
        raise ValueError(f"found {len(c)} tick candidates for {len(labels)} labels: {c}")
    best, err = None, float("inf")
    n = len(c)
    k = len(labels)
    if math.comb(n, k) > 200000:
        raise ValueError(f"too many tick candidates ({n}) for {k} labels")
    for sub in combinations(c, k):
        if must is not None and must not in sub:
            continue
        s = np.array(sub)
        b, a = np.polyfit(s, lab, 1)
        e = float(np.max(np.abs(s - (lab - a) / b)))
        if e < err:
            best, err = list(sub), e
    return best


class Cal:
    pass


def calibrate(image, xlabels, ylabels, frac=0.5, xrow_hint=None, ycol_hint=None, tick=(15, 120),
              tick_w=30, x_side="both", y_side="both", xspan=None, yspan=None, ylog=False, thr=None,
              y_from_right=False, y_zero_on_axis=False, x_zero_on_axis=False):
    """Axes and ticks. xlabels left to right, ylabels bottom to top (printed values)."""
    ink = ink_mask(image, thr)
    H, W = ink.shape
    rl = np.array([D._longest_run(ink[r])[0] for r in range(H)])
    if xrow_hint is None:
        xb = _bands(rl >= frac * W)[-1]
    else:
        lo = max(0, xrow_hint - 60)
        loc = rl[lo:xrow_hint + 60].max()
        xb = min(_bands(rl >= 0.8 * loc), key=lambda b: abs((b[0] + b[1]) / 2 - xrow_hint))
    r0, r1 = xb
    cl = np.array([D._longest_run(ink[:, c])[0] for c in range(W)])
    if ycol_hint is None:
        bands = _bands(cl >= frac * H)
        yb = bands[-1] if y_from_right else bands[0]
    else:
        lo = max(0, ycol_hint - 60)
        loc = cl[lo:ycol_hint + 60].max()
        yb = min(_bands(cl >= 0.8 * loc), key=lambda b: abs((b[0] + b[1]) / 2 - ycol_hint))
    c0, c1 = yb
    tmin, tmax = tick
    xs = range(*(xspan or (0, W)))
    below = {c: _run_from(ink[r1 + 1:, c]) for c in xs}
    above = {c: _run_from(ink[:r0, c][::-1]) for c in xs}

    def pick(a, b, side):
        if side == "below" or side == "right":
            return a
        if side == "above" or side == "left":
            return b
        return {k: a[k] if tmin <= a[k] <= tmax else b[k] for k in a}

    xlen = pick(below, above, x_side)
    xlen = {c: n for c, n in xlen.items() if not (c0 - tick_w <= c <= c1 + tick_w)} if x_side != "below" else xlen
    xc = _groups(sorted(c for c, n in xlen.items() if tmin <= n <= tmax), tick_w)
    ys = range(*(yspan or (0, r0 - 4)))
    right = {r: _run_from(ink[r, c1 + 1:]) for r in ys}
    left = {r: _run_from(ink[r, :c0][::-1]) for r in ys}
    ylen = pick(right, left, y_side)
    yc = _groups(sorted(r for r, n in ylen.items() if tmin <= n <= tmax), tick_w)
    ymust = xmust = None
    if y_zero_on_axis:  # the lowest label sits on the x axis line itself
        ymust = (r0 + r1) / 2 + 0.5
        yc = sorted([r for r in yc if r < ymust - 10] + [ymust])
    if x_zero_on_axis:  # the leftmost label sits on the y axis line itself
        xmust = (c0 + c1) / 2 + 0.5
        xc = sorted([c for c in xc if c > xmust + 10] + [xmust])
    cal = Cal()
    cal.ink, cal.H, cal.W = ink, H, W
    cal.xband, cal.yband = (r0, r1), (c0, c1)
    cal.xcands, cal.ycands = xc, yc
    xt = _subset(xc, xlabels, xmust)
    yt = _subset(yc, ylabels[::-1], ymust)[::-1]  # rows increase downward: bottom label at the largest row
    yt = sorted(yt, reverse=True)
    cal.x = D.Axis("linear", list(zip(xt, xlabels)))
    cal.y = D.Axis("log10" if ylog else "linear", list(zip(yt, ylabels)))
    cal.xmis = max(cal.x.residual_px, 0.5)
    cal.ymis = max(cal.y.residual_px, 0.5)
    return cal


def plot_mask(cal, box=None, exclude=()):
    """Ink inside the plot, without the axis bands and the excluded boxes (c0, r0, c1, r1)."""
    m = cal.ink.copy()
    r0, r1 = cal.xband
    c0, c1 = cal.yband
    m[r0 - 2:, :] = False
    m[:, :c1 + 3] = False
    if box is not None:
        b0, q0, b1, q1 = box
        keep = np.zeros_like(m)
        keep[q0:q1, b0:b1] = True
        m &= keep
    for e0, f0, e1, f1 in exclude:
        m[f0:f1, e0:e1] = False
    return m


def markers(cal, mask, radius, min_area, kind="any", open_max=0.93, big=1.8):
    """Connected blobs left after filling holes and opening with a disk of `radius`."""
    filled = ndi.binary_fill_holes(mask)
    yy, xx = np.mgrid[-radius:radius + 1, -radius:radius + 1]
    disk = xx * xx + yy * yy <= radius * radius
    opened = ndi.binary_opening(filled, structure=disk)
    lab, n = ndi.label(opened)
    objs = ndi.find_objects(lab)
    blobs = []
    for i, sl in enumerate(objs, start=1):
        comp = lab[sl] == i
        area = int(comp.sum())
        if area < min_area:
            continue
        inkfrac = float((mask[sl] & comp).sum()) / area
        rr, cc = np.nonzero(comp)
        blobs.append(dict(area=area, inkfrac=inkfrac, row=float(rr.mean() + sl[0].start + 0.5),
                          col=float(cc.mean() + sl[1].start + 0.5), top=sl[0].start, bot=sl[0].stop,
                          left=sl[1].start, right=sl[1].stop, label=i))
    if not blobs:
        return [], lab
    typical = float(np.median([b["area"] for b in blobs]))
    for b in blobs:
        b["open"] = b["inkfrac"] < open_max
        b["merged"] = b["area"] > big * typical
    if kind == "open":
        blobs = [b for b in blobs if b["open"]]
    elif kind == "filled":
        blobs = [b for b in blobs if not b["open"]]
    return blobs, lab


def point_readings(cal, blobs, note=""):
    out = []
    for b in sorted(blobs, key=lambda b: b["col"]):
        x = cal.x.to_value(b["col"])
        y = cal.y.to_value(b["row"])
        half = (b["bot"] - b["top"]) / 2
        if b["merged"]:
            half = max(half, (b["bot"] - b["top"]) / 2)
        h = half + cal.ymis
        a, c = cal.y.to_value(b["row"] - h), cal.y.to_value(b["row"] + h)
        nt = ("open marker" if b["open"] else "filled marker") + (
            "; several overlapping markers read as one blob at its centre, interval its whole height"
            if b["merged"] else "")
        out.append({"x": round(x, 3), "y": y, "lo": min(a, c), "hi": max(a, c), "px": [b["col"], b["row"]],
                    "px_lo": b["row"] - h, "px_hi": b["row"] + h, "note": (note + "; " if note else "") + nt})
    return out


def erase(mask, lab, blobs, grow=4):
    m = mask.copy()
    sel = np.isin(lab, [b["label"] for b in blobs])
    sel = ndi.binary_dilation(sel, iterations=grow)
    m[sel] = False
    return m


def curve_readings(cal, mask, at, seed, max_gap=60, note=""):
    path = D.trace(mask, seed, max_gap=max_gap)
    out = []
    for xv in at:
        pc = cal.x.to_pixel(xv)
        col = int(math.floor(pc))
        if col not in path:
            near = [c for c in path if abs(c - col) <= 3]
            if not near:
                out.append({"x": xv, "y": None, "note": "the followed curve does not reach this x"})
                continue
            col = min(near, key=lambda c: abs(c - col))
        centre, half, amb = path[col]
        l, r = path.get(col - 3), path.get(col + 3)
        slope = abs((r[0] - l[0]) / 6) if (l and r) else 0.0
        h = half + 0.5 + slope * (abs(pc - col - 0.5) + cal.xmis) + cal.ymis
        y = cal.y.to_value(centre)
        a, c = cal.y.to_value(centre - h), cal.y.to_value(centre + h)
        nt = note
        if amb:
            nt = (nt + "; " if nt else "") + "curve merged with another line or marker here; interval covers the merged run"
        out.append({"x": xv, "y": y, "lo": min(a, c), "hi": max(a, c), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": nt})
    return out
