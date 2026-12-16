"""SI Fig. 16 (p. 34), panels a-d: four dots per colour, GLIF1-GLIF4, joined by a polyline in
the order of model complexity ('Solid lines accentuate the progression of GLIF model
complexity'). Black dots: adjusted Rand index (left axis); red dots: adjusted VOI (right axis).
The x axis is the median % explained variance (a, b) or the median subthreshold voltage
difference measure (c, d). The panel is an embedded raster, blurred at 900 dpi.

Calibration, from the image only:
- the frame is gray: a mask of unsaturated pixels darker than 245 (the ticks are faint); the frame lines are the longest
  columns (left, right) and the lowest long row (bottom);
- ticks are the short inward marks on the frame lines; the corner values sit on the frame
  lines themselves: the x labels run from the left frame line to the right one, the left y
  labels from the bottom frame line to the top one, likewise the right (red) labels; the
  inner ticks are matched in order to the inner labels and a straight line fitted (misfit kept).

Reading the dots:
- a colour mask (black: max channel < 90; red: within 100 of pure red) is opened with a square
  of 0.6 of the dot diameter (1.2 times the largest inscribed radius in the mask), which removes the
  thinner lines; of the remaining blobs, the compact ones (bounding box near square, filled at
  least 60%; the opening squares a disc) at least half the largest's area are the dots, and
  their centroids are read;
- two dots are joined when at least 85% of the points on the segment between them (outside
  the dots) lie on the colour mask; the joins form a path; GLIF1 is the end of the path with
  the lower score (lower on its axis), GLIF4 the other end (the labels in the figure show
  this order);
- a dot drawn under a dot and line of the other colour (black GLIF1 in panels b and d) is not
  seen; when this colour's path is shorter than the other's, each visible dot takes the level
  of the other path's dot at the same x (both colours share the x measure), and the hidden one
  is not read;
- each value's 95% interval is 6 px (about one pixel of the embedded raster) plus the
  calibration misfit.
"""

from __future__ import annotations

import importlib.util
import os

import numpy as np
from scipy import ndimage

_s = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


HALF = 6.0  # px: about one pixel of the embedded raster at 900 dpi


def gray_mask(image, thr=245):
    """Unsaturated ink; the tick marks are faint (gray about 200 in the raster)."""
    a = L.rgb(image)
    return (a.max(axis=2) < thr) & ((a.max(axis=2) - a.min(axis=2)) < 40)


def _inner(ticks, lo, hi, margin=15):
    return sorted(t for t, _ in ticks if lo + margin < t < hi - margin)


def _ticks(light, lines, start, step):
    """Tick marks along an axis line: for each position along it, the run of light ink
    starting just beyond the dark core (`start`, moving by `step` = +1 or -1 across the line);
    the frame's anti-aliasing halo gives a short run everywhere, a tick a run at least 6 px
    longer than the median. `lines` is a list of (position, 1-D light-ink profile across)."""
    runs = {}
    for p, prof in lines:
        n, i = 0, start
        while 0 <= i < len(prof) and prof[i]:
            n += 1
            i += step
        runs[p] = n
    base = float(np.median(list(runs.values())))
    pos = sorted(p for p, n in runs.items() if n >= base + 6)
    return [((a + b) / 2, 0) for a, b in L._groups(pos, gap=1) if b - a < 40]


def calibrate(image, xl, yl, yr):
    g = gray_mask(image, 150)
    light = gray_mask(image, 245)
    H, W = g.shape
    la = L.vaxis(g, (0, W // 2), pick="first")
    ra = L.vaxis(g, (W // 2, W), pick="last")
    ba = L.haxis(g, (H // 2, H), pick="last")
    top = la["rows"][0]
    rows = range(la["rows"][0], la["rows"][1])
    la["in"] = _ticks(light, [(r, light[r]) for r in rows], la["c1"] + 1, 1)
    ra["out"] = _ticks(light, [(r, light[r]) for r in rows], ra["c0"] - 1, -1)
    ba["up"] = _ticks(light, [(c, light[:, c]) for c in range(ba["cols"][0], ba["cols"][1])], ba["r0"] - 1, -1)

    def axis(inner_pos, first, last, labels):
        inner = inner_pos
        if len(inner) > len(labels) - 2:
            inner = L.D.regular_ticks(inner)
        if len(inner) != len(labels) - 2:
            raise L.D.CalibrationError(f"ticks {inner}, expected {len(labels) - 2} inner")
        marks = [(first, float(labels[0]))] + list(zip(inner, [float(v) for v in labels[1:-1]])) + [(last, float(labels[-1]))]
        return L.D.Axis("linear", marks)

    x_axis = axis(_inner(ba["up"], la["col"], ra["col"]), la["col"], ra["col"], xl)
    yl_axis = axis(sorted(_inner(la["in"], top, ba["row"]), reverse=True), ba["row"], top, yl)
    yr_axis = axis(sorted(_inner(ra["out"], top, ba["row"]), reverse=True), ba["row"], top, yr)
    box = (la["c1"] + 2, top + 3, ra["c0"] - 2, ba["r0"] - 2)
    return x_axis, yl_axis, yr_axis, box


def dots(image, color, box):
    if color == "black":
        m = L.rgb(image).max(axis=2) < 90
    else:
        m = L.mask_color(image, (255, 0, 0), 100)
    c0, r0, c1, r1 = box
    inner = np.zeros_like(m)
    inner[r0 - 25:r1 + 25, c0 - 25:c1 + 25] = True
    m &= inner
    lab, n = ndimage.label(m)
    sl = ndimage.find_objects(lab)
    # opening size: just over half a dot's diameter (the largest inscribed radius in the mask
    # is a dot's), which no line survives
    rmax = float(ndimage.distance_transform_edt(m).max())
    k = max(3, int(1.2 * rmax))
    opened = ndimage.binary_opening(m, structure=np.ones((k, k)))
    lab2, n2 = ndimage.label(opened)
    cand = []
    for i, sl in enumerate(ndimage.find_objects(lab2), start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        area = float((lab2[sl] == i).sum())
        if 0.7 <= w / h <= 1.4 and area / (w * h) >= 0.6:  # a disc (squared by the opening), not a glyph
            r, c = ndimage.center_of_mass(lab2[sl] == i)
            cand.append((float(c + sl[1].start), float(r + sl[0].start), area))
    if not cand:
        return [], m, k
    amax = max(a for _, _, a in cand)
    pts = [(c, r) for c, r, a in cand if a >= 0.5 * amax]
    return pts, m, k


def path(pts, m, rad, start_low=True):
    n = len(pts)
    mm = ndimage.binary_dilation(m, iterations=3)
    adj = {i: set() for i in range(n)}
    for i in range(n):
        for j in range(i + 1, n):
            (x1, y1), (x2, y2) = pts[i], pts[j]
            d = np.hypot(x2 - x1, y2 - y1)
            ts = [t for t in np.linspace(0, 1, 80) if rad < t * d < d - rad]
            if not ts:
                continue
            on = [mm[int(round(y1 + t * (y2 - y1))), int(round(x1 + t * (x2 - x1)))] for t in ts]
            if np.mean(on) >= 0.85:
                adj[i].add(j)
                adj[j].add(i)
    keep = [i for i in range(n) if adj[i]]  # candidates no line reaches are not on this path
    pts = [pts[i] for i in keep]
    remap = {old: new for new, old in enumerate(keep)}
    adj = {remap[i]: {remap[j] for j in adj[i]} for i in keep}
    n = len(pts)
    ends = [i for i in range(n) if len(adj[i]) == 1]
    if len(ends) != 2 or any(len(a) > 2 for a in adj.values()):
        raise L.D.CalibrationError(f"dots do not form one path: {adj}")
    # lower score = larger row
    start = max(ends, key=lambda i: pts[i][1]) if start_low else min(ends, key=lambda i: pts[i][1])
    order, prev = [start], None
    while len(order) < n:
        nxt = [j for j in adj[order[-1]] if j != prev]
        prev = order[-1]
        order.append(nxt[0])
    return [pts[i] for i in order]


def read(image, at, color, what, xl, yl, yr, start_low=True, single=False):
    """single: one colour only (SI Fig. 15b); start_low=False: the first level is the path's
    higher end (SI Fig. 15b, where GLIF1 is labelled at the upper end)."""
    x_axis, yl_axis, yr_axis, box = calibrate(image, xl, yl, yr)
    pts, m, k = dots(image, color, box)
    seq = path(pts, m, k, start_low)
    oseq = []
    if not single:
        other = "red" if color == "black" else "black"
        opts, om, ok_ = dots(image, other, box)
        oseq = path(opts, om, ok_)
    levels = list(seq)
    how = ""
    if len(seq) < len(oseq):
        # some dots of this colour are hidden under the other colour's: the two colours share
        # the x measure, so each visible dot takes the level of the other path's dot at its x
        levels = [None] * len(oseq)
        for p in seq:
            j = min(range(len(oseq)), key=lambda j: abs(oseq[j][0] - p[0]))
            if abs(oseq[j][0] - p[0]) <= k:
                levels[j] = p
        how = "; level from the other colour's path (same x)"
    out = []
    extra, why = 0.0, how
    for s in at:
        i = int(round(float(s))) - 1
        if i >= len(levels) or levels[i] is None:
            out.append({"x": float(s), "y": None, "note": "dot hidden under the other colour's dot and line"})
            continue
        c, r = levels[i]
        if what == "x":
            h = HALF + extra + L.misfit(x_axis)
            v, a, b = x_axis.to_value(c), x_axis.to_value(c - h), x_axis.to_value(c + h)
            out.append({"x": float(s), "y": v, "lo": min(a, b), "hi": max(a, b), "px": [c, r],
                        "note": f"horizontal position of dot {i + 1} along the path"})
        else:
            ax = yl_axis if color == "black" else yr_axis
            out.append(L.reading(float(s), ax, r, HALF + extra, c, note=f"dot {i + 1} along the path" + why))
    return out
