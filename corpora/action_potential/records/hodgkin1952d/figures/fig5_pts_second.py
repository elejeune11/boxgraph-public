"""Fig. 5 (p. 12), second reading: the open markers (n_inf of axons 15, 17, 18, 20, 21).

Independent of the first reading: its own crop, its own calibration, its own marker finder.

Calibration. The scan is turned by about half a degree, so the two axes are fitted as
lines (the outer edge of each axis line, robustly, moved in by half the line's width) and
every position is expressed in the oblique frame they make: a point is projected on the x
axis along the y axis direction, and on the y axis along the x axis direction. The tick
marks are found in a band just inside each axis and matched to the printed labels
(-110 ... +60 mV, the tall tick being 0; 0.1 ... 1.0), and a straight line is fitted to
them; the misfit of that fit goes into every interval.

Markers. An open marker encloses paper: the enclosed white regions inside the plot are
found, and each one of a marker's size is a marker: its position is the centroid of the
region's convex hull (the centre of a circle, square or diamond, the centroid of a
triangle). Smaller regions are gaps between the strokes of neighbouring markers or markers
almost hidden under others, and are not read; nor is a region standing alone with a waist,
which is two markers whose insides run together. A marker whose enclosed paper is cut by
a neighbour's stroke, or partly covered, is read with a wider interval.
"""

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull

X_LABELS = [-110, -100, -90, -80, -70, -60, -50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50, 60]
Y_LABELS = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]   # from the top down


def _runs(v):
    """(start, end) of each run of True in a 1-D array, end inclusive."""
    v = np.asarray(v, dtype=bool)
    d = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def _robust_line(t, u):
    """u = a + b t, least squares with the outliers clipped."""
    t, u = np.asarray(t, float), np.asarray(u, float)
    keep = np.isfinite(u)
    for _ in range(8):
        b, a = np.polyfit(t[keep], u[keep], 1)
        res = u - (a + b * t)
        s = max(1.0, 1.4826 * np.nanmedian(np.abs(res[keep] - np.nanmedian(res[keep]))))
        new = np.isfinite(u) & (np.abs(res) < 3 * s)
        if (new == keep).all():
            break
        keep = new
    return a, b, int(keep.sum())


def axes_frame(ink):
    """The two axis lines (centres) and their width."""
    h, w = ink.shape
    # y axis: in each row, the first run of ink of an axis line's width, left of the plot
    c_lo, c_hi = int(0.07 * w), int(0.105 * w)
    rows, left, wid = [], [], []
    for r in range(int(0.04 * h), int(0.85 * h)):
        for a, b in _runs(ink[r, c_lo:c_hi]):
            if 10 <= b - a + 1 <= 28:
                rows.append(r)
                left.append(c_lo + a)
                wid.append(b - a + 1)
            break
    wy = float(np.median(wid))
    a1, b1, n1 = _robust_line(rows, left)
    a1 += wy / 2.0                      # centre of the line: col = a1 + b1 row
    # x axis: in each column, the lowest run of ink of an axis line's width, above the labels
    r_lo, r_hi = int(0.85 * h), int(0.89 * h)
    cols, bottom, wid = [], [], []
    for c in range(int(0.09 * w), int(0.94 * w)):
        rr = _runs(ink[r_lo:r_hi, c])
        if rr:
            a, b = rr[-1]
            if 10 <= b - a + 1 <= 28:
                cols.append(c)
                bottom.append(r_lo + b + 1)
                wid.append(b - a + 1)
    wx = float(np.median(wid))
    a2, b2, n2 = _robust_line(cols, bottom)
    a2 -= wx / 2.0                      # centre of the line: row = a2 + b2 col
    return {"a1": a1, "b1": b1, "a2": a2, "b2": b2, "wy": wy, "wx": wx, "n1": n1, "n2": n2}


def to_frame(f, c, r):
    """Oblique coordinates: s = column where the point meets the x axis going along the y axis
    direction; t = row where it meets the y axis going along the x axis direction."""
    k = 1.0 - f["b1"] * f["b2"]
    s = (c - f["b1"] * (r - f["a2"])) / k
    t = (r - f["b2"] * (c - f["a1"])) / k
    return s, t


def find_ticks(ink, f):
    """Tick marks in a band just inside each axis: centres (in s or t) and how long each is."""
    h, w = ink.shape
    # x ticks: walk along the axis, look 18..34 px above its upper edge
    xt = []
    cols = np.arange(int(f["a1"] + f["wy"]) + 6, w - 5)
    prof = np.zeros(len(cols), bool)
    for i, c in enumerate(cols):
        top = f["a2"] + f["b2"] * c - f["wx"] / 2.0
        r0, r1 = int(round(top - 34)), int(round(top - 18))
        prof[i] = ink[r0:r1, c].mean() > 0.6
    for a, b in _runs(prof):
        if 6 <= b - a + 1 <= 30:
            c = 0.5 * (cols[a] + cols[b] + 1)
            top = f["a2"] + f["b2"] * c - f["wx"] / 2.0
            ci = int(round(c))
            r = int(round(top - 20))
            while r > 0 and ink[r, ci - 2:ci + 3].mean() > 0.5:
                r -= 1
            s, _ = to_frame(f, c, top - 26)
            xt.append({"s": s, "c": c, "len": top - r, "w": b - a + 1})
    # y ticks: walk up the axis, look 18..34 px right of its right edge
    yt = []
    rows = np.arange(5, int(f["a2"] + f["b2"] * f["a1"] - f["wx"]) - 6)
    prof = np.zeros(len(rows), bool)
    for i, r in enumerate(rows):
        right = f["a1"] + f["b1"] * r + f["wy"] / 2.0
        c0, c1 = int(round(right + 18)), int(round(right + 34))
        prof[i] = ink[r, c0:c1].mean() > 0.6
    for a, b in _runs(prof):
        if 6 <= b - a + 1 <= 30:
            r = 0.5 * (rows[a] + rows[b] + 1)
            right = f["a1"] + f["b1"] * r + f["wy"] / 2.0
            ri = int(round(r))
            c = int(round(right + 20))
            while c < w - 1 and ink[ri - 2:ri + 3, c].mean() > 0.5:
                c += 1
            _, t = to_frame(f, right + 26, r)
            yt.append({"t": t, "r": r, "len": c - right, "w": b - a + 1})
    return xt, yt


def _regular(pos, n):
    """The n positions, of those found, that are most nearly equally spaced (the rest are
    not ticks: the curve crossing the band, a speck)."""
    pos = sorted(pos)
    best = None
    for i in range(len(pos)):
        for j in range(i + 1, len(pos)):
            for m in range(1, n):          # pos[i], pos[j] are m steps apart
                step = (pos[j] - pos[i]) / m
                if step <= 0:
                    continue
                for first in range(0, n - m):   # pos[i] is tick number `first`
                    origin = pos[i] - first * step
                    want = origin + step * np.arange(n)
                    d = np.abs(np.subtract.outer(want, pos))
                    near = d.min(axis=1)
                    if (near < 0.08 * step).all():
                        score = float(near.sum())
                        if best is None or score < best[0]:
                            best = (score, [pos[k] for k in d.argmin(axis=1)])
    if best is None:
        raise ValueError(f"no {n} equally spaced ticks among {len(pos)} candidates")
    return best[1]


def calibrate(ink):
    f = axes_frame(ink)
    xt, yt = find_ticks(ink, f)
    xs = _regular([t["s"] for t in xt], len(X_LABELS))
    ys = _regular([t["t"] for t in yt], len(Y_LABELS))
    # the tall tick is the one labelled 0
    lens = {round(t["s"], 3): t["len"] for t in xt}
    tall = max(xs, key=lambda s: lens[round(s, 3)])
    if xs.index(tall) != X_LABELS.index(0):
        raise ValueError("the tall x tick is not where the label 0 is")
    kx = np.polyfit(xs, X_LABELS, 1)
    ky = np.polyfit(ys, Y_LABELS, 1)
    rx = np.polyval(kx, xs) - np.array(X_LABELS)
    ry = np.polyval(ky, ys) - np.array(Y_LABELS)
    # the y = 0 label is the x axis itself: an independent check of the y fit
    _, t0 = to_frame(f, f["a1"], f["a2"] + f["b2"] * f["a1"])
    return {"frame": f, "kx": kx, "ky": ky, "xs": xs, "ys": ys,
            "x_misfit": float(np.abs(rx).max()), "y_misfit": float(np.abs(ry).max()),
            "y_at_axis": float(np.polyval(ky, t0))}


def value(cal, c, r):
    s, t = to_frame(cal["frame"], c, r)
    return float(np.polyval(cal["kx"], s)), float(np.polyval(cal["ky"], t))


def _hull(points):
    """Convex hull of (col, row) points: its centroid, area and bounding box."""
    hull = ConvexHull(points)
    v = points[hull.vertices].astype(float)
    x, y = v[:, 0], v[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y1 - x1 * y
    area = cross.sum() / 2.0
    cx = ((x + x1) * cross).sum() / (6 * area)
    cy = ((y + y1) * cross).sum() / (6 * area)
    return {"c": cx, "r": cy, "area": abs(area), "box": (x.min(), y.min(), x.max(), y.max())}


def find_markers(ink, cal, legend_from=0.0):
    """Open markers inside the plot: groups of enclosed paper, with their hulls."""
    h, w = ink.shape
    f = cal["frame"]
    paper, n = ndi.label(~ink)
    border = set(np.unique(np.concatenate([paper[0], paper[-1], paper[:, 0], paper[:, -1]])))
    objs = ndi.find_objects(paper)
    pieces = np.zeros_like(ink)
    for i, sl in enumerate(objs, start=1):
        if i in border or sl is None:
            continue
        m = paper[sl] == i
        area = int(m.sum())
        if not 40 <= area <= 4000:
            continue
        rr, cc = np.nonzero(m)
        c, r = sl[1].start + cc.mean(), sl[0].start + rr.mean()
        s, t = to_frame(f, c, r)
        x, y = float(np.polyval(cal["kx"], s)), float(np.polyval(cal["ky"], t))
        if not (-118 < x < 62 and 0.02 < y < 1.05):
            continue                               # tick labels, legend text
        if x > 3 and y > 0.55:
            continue                               # the legend's own markers
        pieces[sl] |= m
    return pieces


def read(image, at):
    gray = image.astype(float).mean(axis=2)
    ink = gray < 128
    return markers(ink, calibrate(ink))


def markers(ink, cal):
    pieces = find_markers(ink, cal)
    lab, n = ndi.label(pieces)
    # pieces that share a stroke (they touch after growing by NEAR px) belong to markers that overlap
    glab, _ = ndi.label(ndi.binary_dilation(pieces, iterations=NEAR))
    found = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        rr, cc = np.nonzero(m)
        if len(rr) < MIN_AREA:
            continue                      # a gap between strokes, or a marker almost hidden: not read
        pts = np.column_stack([sl[1].start + cc, sl[0].start + rr])
        hl = _hull(pts)
        hl["npx"] = len(rr)
        hl["group"] = int(glab[pts[0, 1], pts[0, 0]])
        found.append(hl)
    px_y = abs(1.0 / cal["ky"][0])       # px per unit of n
    res = []
    for hl in sorted(found, key=lambda h: (h["c"], h["r"])):
        x0, y0, x1, y1 = hl["box"]
        bw, bh = x1 - x0 + 1, y1 - y0 + 1
        alone = sum(1 for o in found if o["group"] == hl["group"]) == 1
        if alone and hl["npx"] / hl["area"] < MIN_SOLID:
            continue                      # one enclosed region with a waist: two markers run together
        part = hl["npx"] < PART_AREA
        x, y = value(cal, hl["c"], hl["r"])
        # 95% interval of the centre, in px: a marker standing alone 4; one that shares a stroke
        # with another marker (its enclosed paper may be cut) 8; one partly covered 14
        e = 14.0 if part else (4.0 if alone else 8.0)
        dy = e / px_y + cal["y_misfit"]
        res.append({"x": round(x, 3), "y": round(y, 4), "lo": round(y - dy, 4), "hi": round(y + dy, 4),
                    "px": [float(hl["c"]), float(hl["r"])],
                    "px_lo": float(hl["r"] - e), "px_hi": float(hl["r"] + e),
                    "note": ("open marker" + ("" if alone else ", sharing a stroke with another")
                             + (", partly covered" if part else "")
                             + f"; enclosed paper {hl['npx']} px, {bw:.0f} x {bh:.0f}")})
    return res


NEAR = 12         # px: pieces closer than twice this share a stroke
MIN_AREA = 580    # px^2 of enclosed paper: the smallest marker read has 599, the largest gap between strokes 560
PART_AREA = 780   # px^2: a whole triangle (the smallest marker) encloses more than this
MIN_SOLID = 0.9   # enclosed paper / its convex hull, for a marker standing alone
