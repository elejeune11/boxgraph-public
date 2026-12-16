"""Fig. 9B (p. 14): PRCs of the PD neuron (black dots, measured) and of model neurons (lines).

Calibration (see _cal.py). The frame is the band of rows and columns of dark pixels (gray < 110)
that span most of the crop. x: ticks below the bottom axis line (they point outwards), all ticks
(majors 0.0, 0.2, ..., 1.0 and the minors between them) form one evenly spaced sequence of step
0.1. y: ticks left of the left axis line, majors 0.5, 0.0, -0.5 and minors every 0.1.

Black ink is gray < 45 (the dark-gray model PRCs are halftoned and mostly lighter; the black dots
and the best-fit line are solid). Dots are the parts of the black mask that contain a disk of
diameter `DISK` px (an opening), which the 18-px-thick best-fit line does not; each opened blob is
grown back within the black mask by 3 px. A blob of several touching dots is split at the local
maxima of its distance transform that are at least 0.6 dot radii deep and `SEP` px apart.
Each dot's centre is the centroid of its region (for a split blob, the peak of the distance
transform; a peak must be at least DEEP = 0.8 dot half-heights deep, which the 18-px line is
not). 95% interval in y: a quarter of the dot's height for a lone dot, half of it for a dot
in a touching group, added in quadrature to the y calibration misfit.

The best-fit line is the black mask with the dots (grown by 4 px) removed. At each x to read, the
line is the run of black pixels 10-30 px long nearest the line's run in the previous column read
(the first one is taken at x = 0.1, the run nearest the middle of the black runs there that are
10-30 px). Where a dot covers the line at that column, the line centre is interpolated linearly
from the clear columns within 60 px on either side, and the interval is widened accordingly.
"""
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cal as C  # noqa: E402

EW, EH = 30, 23  # the opening element: an ellipse a little smaller than one dot (about 40 x 30 px)
SEP = 18
BLACK = 50
DEEP = 0.8  # a dot's centre lies at least 0.8 of its half-height inside the ink; the line's does not


def calibrate(image):
    g = C.gray(image)
    d = g < 110
    h = C.lines(d, 0, 0.4)
    v = C.lines(d, 1, 0.4)
    top, bot = h[0], h[-1]
    left, right = v[0], v[-1]
    xt = C.ticks(d, bot[0], bot[1], (left[0] - 10, right[1] + 10), +1, "h")
    yt = C.ticks(d, left[0], left[1], (top[0] - 10, bot[1] + 10), -1, "v")
    xa, _ = C.axis_from_all(xt, [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 0.1)
    ya, _ = C.axis_from_all(yt, [0.5, 0.0, -0.5], -0.1)
    box = (left[1] + 1, top[1] + 1, right[0] - 1, bot[0] - 1)
    return g, xa, ya, box


def masks(g, box):
    c0, r0, c1, r1 = box
    blk = g < BLACK
    inside = np.zeros_like(blk)
    # dots cut by the left frame (x = 0) are kept: the frame line itself is removed column-wise
    inside[r0 + 3:r1 - 2, c0:c1 - 2] = True
    blk &= inside
    # the zero line (thin, horizontal) is not a dot; the opening removes it anyway
    yy, xx = np.mgrid[-EH // 2:EH // 2 + 1, -EW // 2:EW // 2 + 1]
    disk = (xx / (EW / 2)) ** 2 + (yy / (EH / 2)) ** 2 <= 1
    core = ndi.binary_opening(blk, structure=disk)
    # a sliver where the line meets the dark-gray band holds the element only just: keep cores
    # at least 1.25 times the element's area
    lab, n = ndi.label(core)
    if n:
        ar = ndi.sum(core, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool)
        keep[1:] = ar >= 1.25 * disk.sum()
        core = keep[lab]
    dots = ndi.binary_dilation(core, iterations=3) & blk
    return blk, dots


def edge_dots(g, box, xa, ya):
    """Dots centred on the left frame (stimulus phase 0), of which only the right half is drawn:
    in the 18 px strip right of the frame, black runs 22-40 px tall that an opening with the right
    half of the element keeps."""
    c0, r0, c1, r1 = box
    blk = g < BLACK
    strip = np.zeros_like(blk)
    strip[r0 + 3:r1 - 2, c0:c0 + 18] = True
    blk &= strip
    half = np.ones((EH, 10), bool)
    core = ndi.binary_opening(blk, structure=half)
    lab, n = ndi.label(core)
    out = []
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        h = sl[0].stop - sl[0].start
        if 22 <= h <= 40:
            r = (sl[0].start + sl[0].stop - 1) / 2
            y = ya.val(r)
            dy = np.hypot(0.25 * h, ya.misfit) * ya.per_px()
            out.append({"x": 0.0, "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                        "px": [float(c0), float(r)],
                        "note": "dot cut by the frame at phase 0 (x taken as 0.0, +/- 0.01)"})
    return out


def read_dots(image):
    g, xa, ya, box = calibrate(image)
    blk, dots = masks(g, box)
    lab, n = ndi.label(dots)
    objs = ndi.find_objects(lab)
    areas = ndi.sum(dots, lab, range(1, n + 1))
    heights = [s[0].stop - s[0].start for s in objs]
    widths = [s[1].stop - s[1].start for s in objs]
    single = float(np.median(areas))
    h1 = float(np.median([h for h, a in zip(heights, areas) if a < 1.4 * single]))
    w1 = float(np.median([w for w, a in zip(widths, areas) if a < 1.4 * single]))
    out = []
    dist = ndi.distance_transform_edt(dots)
    for k in range(1, n + 1):
        sl = objs[k - 1]
        reg = lab[sl] == k
        a = areas[k - 1]
        if a < 0.3 * single:
            continue
        if a < 1.4 * single:
            r, c = ndi.center_of_mass(reg)
            cen = [(sl[0].start + r, sl[1].start + c)]
            grp = False
        else:
            dd = dist[sl] * reg
            mx = ndi.maximum_filter(dd, size=SEP) == dd
            pk = np.argwhere(mx & (dd >= DEEP * h1 / 2))
            # merge peaks closer than SEP (plateaus)
            cen = []
            for r, c in pk:
                if all((r - r2) ** 2 + (c - c2) ** 2 >= SEP ** 2 for r2, c2 in cen):
                    cen.append((r, c))
            cen = [(sl[0].start + r, sl[1].start + c) for r, c in cen]
            grp = True
        for r, c in cen:
            hy = (0.5 if grp else 0.25) * h1
            hx = (0.5 if grp else 0.25) * w1
            dy = np.hypot(hy, ya.misfit) * ya.per_px()
            dx = np.hypot(hx, xa.misfit) * xa.per_px()
            y = ya.val(r)
            x = xa.val(c)
            out.append({"x": float(x), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                        "px": [float(c), float(r)],
                        "note": ("dot in a touching group of %d" % len(cen) if grp else "lone dot")
                        + "; x +/- %.3f" % dx})
    out = [o for o in out if o["px"][0] > box[0] + 18] + edge_dots(g, box, xa, ya)
    out.sort(key=lambda o: (o["x"], o["y"]))
    return out


def read_line(image, at):
    g, xa, ya, box = calibrate(image)
    blk, dots = masks(g, box)
    # the line is solid black (gray < 35); a column where a dot sits on the line gives a run too
    # long for the line, and is a gap in the trace
    line = (g < 35) & blk

    def runs(c):
        col = line[:, c]
        idx = np.nonzero(col)[0]
        out = []
        if len(idx) == 0:
            return out
        s = p = idx[0]
        for r in list(idx[1:]) + [None]:
            if r is not None and r == p + 1:
                p = r
                continue
            out.append((s, p))
            if r is not None:
                s = p = r
        return out

    r_lo, r_hi = box[1] + 40, box[3] - 40   # clear of the frame and its inward ticks
    c_lo, c_hi = box[0] + 4, box[2] - 4

    def cands(c):
        return [(a, b) for a, b in runs(c) if 12 <= b - a + 1 <= 30 and r_lo <= a and b <= r_hi]

    # seeds: the darkest run 12-30 px tall in the first column from x = 0.35, 0.7 and 0.95
    # rightwards that has one; the line is traced both ways from each seed, a later seed only
    # where the earlier traces did not reach
    trace = {}
    for xs in (0.35, 0.7, 0.95):
        cs = int(round(xa.pix(xs)))
        while cs < c_hi and not cands(cs):
            cs += 1
        if cs in trace or not cands(cs):
            continue
        a, b = min(cands(cs), key=lambda ab: g[ab[0]:ab[1] + 1, cs].mean())
        trace[cs] = ((a + b) / 2, b - a + 1)
        _follow(trace, cs, cands, c_lo, c_hi)
    traced = sorted(trace)
    return _at(trace, traced, at, xa, ya, c_lo, c_hi)


def _follow(trace, cs, cands, c_lo, c_hi):
    for step in (1, -1):
        prev = trace[cs][0]
        slope = 0.0
        last_c = cs
        c = cs + step
        while c_lo <= c <= c_hi:
            if c in trace and c != cs:
                break
            pred = prev + slope * (c - last_c)
            tol = 5 + 0.1 * abs(c - last_c)
            q = [((a + b) / 2, b - a + 1) for a, b in cands(c) if abs((a + b) / 2 - pred) <= tol]
            if q:
                m, w = min(q, key=lambda t: abs(t[0] - pred))
                if abs(c - last_c) <= 3:
                    slope = 0.9 * slope + 0.1 * (m - prev) / (c - last_c)
                trace[c] = (m, w)
                prev, last_c = m, c
            elif abs(c - last_c) > 250:
                break
            c += step


def _at(trace, traced, at, xa, ya, c_lo, c_hi):
    out = []
    for x in at:
        c0 = xa.pix(x)
        c = int(round(min(max(c0, c_lo), c_hi)))
        edge = "; read at the first column inside the frame" if abs(c - c0) > 0.5 else ""
        if c in trace:
            r, w = trace[c]
            half, note = w / 2, "line centre, run of %d px" % w
        else:
            left = [k for k in traced if k < c]
            right = [k for k in traced if k > c]
            if left and right and right[0] - left[-1] <= 250:
                l, rr = left[-1], right[0]
                r = trace[l][0] + (trace[rr][0] - trace[l][0]) * (c - l) / (rr - l)
                half = 9 + abs(trace[rr][0] - trace[l][0]) / 4
                note = "covered by a dot: interpolated between columns %d and %d" % (l, rr)
            elif (left or right) and abs((left or right)[-1 if left else 0] - c) <= 8:
                k = left[-1] if left else right[0]
                r, half, note = trace[k][0], 12.0, "nearest traced column %d" % k
            else:
                out.append({"x": x, "y": None, "note": "line not traced here"})
                continue
        y = ya.val(r)
        dy = np.hypot(half, ya.misfit) * ya.per_px()
        out.append({"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "note": note + edge})
    return out
