"""Fig. 2 (p. 5): current-voltage relations of preparation 116-Af, I (ma/cm^2) against EM (mv).

Calibration. The two axes are the longest dark lines of the crop: the I = 0 line (horizontal,
slightly tilted in the scan) and the EM = 0 line (vertical). Each is fitted as a straight line
through the centre of its dark run, column by column (row by row). The x ticks are short
vertical strokes standing on the I = 0 line (printed -150, -100, 50; the EM = 0 axis itself is
the fourth mark); the y ticks are short horizontal strokes to the right of the EM = 0 axis
(printed 10, 5, -5, -10; the I = 0 axis is the fifth mark). A point is located by its distance
from each axis line (measured along the other axis), so the scan's slight shear is followed;
the scale in each direction is a least-squares fit of the marks, whose largest residual is the
calibration misfit.

Markers. Open markers (circles, triangles, squares; open with a central dot for the washed
series) are found as the light holes they enclose; filled markers as the dark blobs left after
an opening by a disk wider than the lines. A marker's shape is told from the widths of its blob
in its upper, middle and lower parts: a triangle is narrow at the top and wide at the bottom, a
circle narrower at top and bottom than in the middle, a square equally wide throughout and
filled into its corners. Markers that touch others in the dense band at EM = -75 to -40 mv
merge into larger blobs that cannot be split by shape, and are left out.
"""
import itertools

import numpy as np
from scipy import ndimage as ndi

X_LABELS = [-150.0, -100.0, 50.0]   # the x ticks other than the EM = 0 axis, left to right
Y_LABELS = [10.0, 5.0, -5.0, -10.0]  # the y ticks other than the I = 0 axis, top to bottom


def dark(image):
    g = image[..., :3].mean(axis=2) if image.ndim == 3 else image
    return g < 128


def _runs(v):
    v = np.r_[False, v, False].astype(int)
    d = np.diff(v)
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


class Cal:
    def __init__(self, image):
        m = dark(image)
        self.mask = m
        H, W = m.shape
        # vertical axis: the column with most dark pixels; follow its run row by row
        c0 = int(np.argmax(m.sum(0)))
        rows, cols = [], []
        for r in range(H):
            runs = [(a, b) for a, b in _runs(m[r, c0 - 10:c0 + 11]) if a <= 10 <= b]
            if runs and runs[0][1] - runs[0][0] <= 9:
                rows.append(r)
                cols.append(c0 - 10 + (runs[0][0] + runs[0][1] - 1) / 2)
        self.v = np.polyfit(rows, cols, 1)   # column of the EM = 0 axis at a row
        r0 = int(np.argmax(m.sum(1)))
        cs, rs = [], []
        for c in range(W):
            runs = [(a, b) for a, b in _runs(m[r0 - 12:r0 + 13, c]) if a <= 12 <= b]
            if runs and runs[0][1] - runs[0][0] <= 9:
                cs.append(c)
                rs.append(r0 - 12 + (runs[0][0] + runs[0][1] - 1) / 2)
        A = np.polyfit(cs, rs, 1)
        res = np.array(rs) - np.polyval(A, cs)
        keep = np.abs(res) < 2.5
        self.h = np.polyfit(np.array(cs)[keep], np.array(rs)[keep], 1)  # row of the I = 0 axis at a column
        # x ticks: columns where a stroke 4-22 px above the I = 0 axis is dark all the way
        # a tick is not the side of a marker: no marker-sized hole (250-700 px) next to it
        hl, _ = ndi.label(ndi.binary_fill_holes(m) & ~m)
        sizes = np.bincount(hl.ravel())
        roundish = [i for i, sl in enumerate(ndi.find_objects(hl), start=1)
                    if 250 <= sizes[i] <= 700 and min(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) >= 16]
        big = np.isin(hl, roundish)
        cand = []
        for c in range(14, W - 14):
            ra = np.polyval(self.h, c)
            if big[int(ra) - 30:int(ra) - 4, c - 14:c + 15].any():
                continue
            ra = np.polyval(self.h, c)
            rr = range(int(ra) - 30, int(ra) - 4)
            if not m[list(rr), c].all() or m[int(ra) - 48:int(ra) - 36, c - 3:c + 4].any():
                continue
            narrow = 0
            for r in rr:
                for a, b in _runs(m[r, c - 12:c + 13]):
                    if a <= 12 < b and b - a <= 9:
                        narrow += 1
            if narrow >= 12:
                cand.append(c)
        groups = _group(cand)
        cv = np.polyval(self.v, np.polyval(self.h, 0))
        ticks = [(a + b) / 2 for a, b in groups if b - a <= 8 and abs((a + b) / 2 - cv) > 15]
        assert len(ticks) == 3, ticks
        self.xt = ticks
        # y ticks: rows where a stroke from 6 to 26 px right of the EM = 0 axis is dark
        cand = []
        for r in range(H):
            ca = np.polyval(self.v, r)
            seg = m[r, int(ca) + 6:int(ca) + 26]
            if seg.all():
                cand.append(r)
        groups = _group(cand)
        rh = np.polyval(self.h, np.polyval(self.v, H / 2))
        cands = [(a + b) / 2 for a, b in groups if b - a <= 9 and abs((a + b) / 2 - rh) > 15]
        # lines crossing the axis can also pass this test: of the candidates, take the two
        # above and two below the I = 0 axis that, with the axis, best fit the labels
        best = None
        for t in itertools.combinations(sorted(cands), 4):
            if not (t[1] < rh < t[2]):
                continue
            d = np.array([rh - x for x in t] + [0.0])
            ly = np.array(Y_LABELS + [0.0])
            s = (d * ly).sum() / (d * d).sum()
            err = float(np.max(np.abs(d * s - ly)))
            if best is None or err < best[0]:
                best = (err, list(t))
        assert best is not None and best[0] < 0.1, (cands, best)
        self.yt = best[1]
        # scales: distance from the axis line against the printed value, through zero
        dx = np.array([t - np.polyval(self.v, np.polyval(self.h, t)) for t in self.xt] + [0.0])
        lx = np.array(X_LABELS + [0.0])
        self.sx = float((dx * lx).sum() / (dx * dx).sum())      # mv per px
        self.misx = float(np.max(np.abs(dx * self.sx - lx)))    # mv
        cy = np.polyval(self.v, np.array(self.yt))
        dy = np.array([np.polyval(self.h, c) - r for c, r in zip(cy, self.yt)] + [0.0])
        ly = np.array(Y_LABELS + [0.0])
        self.sy = float((dy * ly).sum() / (dy * dy).sum())      # ma/cm^2 per px
        self.misy = float(np.max(np.abs(dy * self.sy - ly)))

    def xy(self, c, r):
        x = (c - np.polyval(self.v, r)) * self.sx
        y = (np.polyval(self.h, c) - r) * self.sy
        return float(x), float(y)

    def row_of(self, c, y):
        return float(np.polyval(self.h, c) - y / self.sy)

    def col_of(self, x, r):
        return float(np.polyval(self.v, r) + x / self.sx)


def _group(idx, gap=1):
    out = []
    for i in idx:
        if out and i - out[-1][1] <= gap:
            out[-1][1] = i
        else:
            out.append([i, i])
    return [(a, b) for a, b in out]


def _shape(sub):
    """Widths of a blob in its upper, middle and lower fifths, and the filling of its corners."""
    h, w = sub.shape
    def width(f):
        r = min(h - 1, max(0, int(round(f * (h - 1)))))
        xs = np.nonzero(sub[max(0, r - 1):r + 2].any(0))[0]
        return (xs.max() - xs.min() + 1) / w if len(xs) else 0.0
    k = max(2, min(h, w) // 5)
    corners = np.mean([sub[:k, :k].mean(), sub[:k, -k:].mean(), sub[-k:, :k].mean(), sub[-k:, -k:].mean()])
    return width(0.15), width(0.5), width(0.85), float(corners)


def classify(sub, opened=False):
    """Shape of a marker blob. `opened`: the blob is a filled marker after the opening,
    whose corners the disk has rounded, so a square is told by how fully it fills its box."""
    top, mid, bot, corn = _shape(sub)
    h, w = sub.shape
    if max(h, w) > 1.35 * min(h, w):
        return None
    if bot - top > 0.35 and corn < 0.45:
        return "triangle"
    if opened and sub.mean() > 0.8 and min(top, mid, bot) > 0.75 and abs(top - bot) < 0.2:
        return "square"
    if not opened and corn > 0.5 and min(top, mid, bot) > 0.75:
        return "square"
    if corn < 0.2 and abs(top - bot) < 0.3 and max(top, bot) < 0.95:
        return "circle"
    return None


def markers(image):
    """All markers that can be told apart: dicts with shape, fill ('open', 'dotted',
    'filled'), centre (column, row) and size (px)."""
    cal = Cal(image)
    m = cal.mask
    out = []
    # open markers: the holes they enclose
    holes = ndi.binary_fill_holes(m) & ~m
    lab, n = ndi.label(holes)
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        sub = lab[sl] == i
        a = int(sub.sum())
        h, w = sub.shape
        # smaller holes are pieces of markers cut by a line
        if a < 110 or max(h, w) > 28 or min(h, w) < 11:
            continue
        full = ndi.binary_fill_holes(sub)
        dot = int((full & ~sub).sum())
        shp = classify(full)
        if shp is None:
            continue
        ys, xs = np.nonzero(full)
        # the hole's centre; a triangle's centroid, which is also where it is plotted
        c = float(xs.mean() + sl[1].start)
        r = float(ys.mean() + sl[0].start)
        if shp == "circle" or shp == "square":
            c = (sl[1].start + sl[1].stop - 1) / 2
            r = (sl[0].start + sl[0].stop - 1) / 2
        out.append({"shape": shp, "fill": "dotted" if dot >= 12 else "open", "px": [c, r],
                    "size": float(max(h, w)), "area": a})
    # filled markers: blobs surviving an opening by a disk 13 px across (the lines are 4-6 px)
    yy, xx = np.mgrid[-6:7, -6:7]
    disk = xx * xx + yy * yy <= 6.2 ** 2
    op = ndi.binary_opening(m, structure=disk)
    lab, n = ndi.label(op)
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        sub = lab[sl] == i
        h, w = sub.shape
        if min(h, w) < 18 or max(h, w) > 40:
            continue
        # not the outline of an open marker: a filled blob has no hole in the full mask
        if (ndi.binary_fill_holes(m[sl]) & ~m[sl])[sub].mean() > 0.05:
            continue
        shp = classify(sub, opened=True)
        # filled circles (the TTX sodium points) are drawn larger than the filled triangles:
        # a smaller round blob is a letter or a piece of a merged marker
        if shp is None or (shp == "circle" and min(h, w) < 30):
            continue
        ys, xs = np.nonzero(sub)
        c = float(xs.mean() + sl[1].start)
        r = float(ys.mean() + sl[0].start)
        out.append({"shape": shp, "fill": "filled", "px": [c, r], "size": float(max(h, w)),
                    "area": int(sub.sum())})
    return cal, out


X_WIN = (-3.0, 33.0)   # mv: where the leakage lines run clear of the other lines and markers
Y_WIN = (0.7, 2.4)     # ma/cm^2


def leak_lines(image):
    """The straight leakage lines right of EM = 0, where they lie in a band (I = 0.7 to 2.4
    ma/cm^2, EM = -3 to 33 mv) that no other line enters: the solid (before) and dotted
    (in tetrodotoxin) lines, drawn on top of each other, above the broken line (after washing).
    Markers are blanked out (every marker found, and every blob an opening leaves, widened by
    6 px); in each column the dark runs in the band are the lines. The runs are split into the
    upper and lower line by two straight lines fitted alternately (each run to the nearer line).
    Returns the calibration and, for each line, its fitted (slope, intercept) of row against
    column with the residual SD, and its runs."""
    cal, ms = markers(image)
    m = cal.mask.copy()
    H, W = m.shape
    rr, cc = np.mgrid[0:H, 0:W]
    yy, xx = np.mgrid[-6:7, -6:7]
    disk = xx * xx + yy * yy <= 6.2 ** 2
    m &= ~ndi.binary_dilation(ndi.binary_opening(m, structure=disk), iterations=6)
    for d in ms:
        c, r = d["px"]
        rad = d["size"] / 2 + 6
        sl = (slice(max(0, int(r - rad)), int(r + rad) + 1), slice(max(0, int(c - rad)), int(c + rad) + 1))
        m[sl] &= (rr[sl] - r) ** 2 + (cc[sl] - c) ** 2 > rad ** 2
    pts = []
    c0, c1 = int(cal.col_of(X_WIN[0], H / 2)), int(cal.col_of(X_WIN[1], H / 2))
    for c in range(c0, c1 + 1):
        top, bot = int(cal.row_of(c, Y_WIN[1])), int(cal.row_of(c, Y_WIN[0]))
        for a, b in _runs(m[top:bot, c]):
            if 2 <= b - a <= 9:
                pts.append((c, top + (a + b - 1) / 2))
    pts = np.array(pts)
    # start: the upper and lower thirds of the runs' rows
    lines = [np.polyfit(pts[:, 0], pts[:, 1], 1) - [0, 15], np.polyfit(pts[:, 0], pts[:, 1], 1) + [0, 15]]
    for _ in range(20):
        d = np.stack([np.abs(pts[:, 1] - np.polyval(L, pts[:, 0])) for L in lines])
        lab = d.argmin(0)
        near = d.min(0) < 8
        lines = [np.polyfit(pts[(lab == k) & near, 0], pts[(lab == k) & near, 1], 1) for k in range(2)]
    out = []
    for k in range(2):
        sel = (lab == k) & near
        res = pts[sel, 1] - np.polyval(lines[k], pts[sel, 0])
        out.append((lines[k], float(res.std()), pts[sel]))
    out.sort(key=lambda t: np.polyval(t[0], (c0 + c1) / 2))   # upper (smaller row) first
    return cal, out


def read_leak(image, at, which, label):
    """Read one leakage line (0 upper, 1 lower) at the EM values `at`, within the band. The
    interval is twice the residual SD of the runs about the fitted line plus half a line
    width (2.5 px), and the y misfit."""
    cal, lines = leak_lines(image)
    L, sd, pts = lines[which]
    res = []
    for xv in at:
        x = float(xv)
        if not (X_WIN[0] <= x <= X_WIN[1]):
            res.append({"x": x, "y": None, "note": f"{label}: outside the band where the line is read"})
            continue
        # the column of x at the line's row (the axes are slightly sheared)
        r = float(np.polyval(L, cal.col_of(x, H_GUESS)))
        c = cal.col_of(x, r)
        r = float(np.polyval(L, c))
        _, y = cal.xy(c, r)
        dpx = 2 * sd + 2.5
        dy = dpx * abs(cal.sy) + cal.misy
        res.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c, r], "px_lo": r - dpx, "px_hi": r + dpx,
                    "note": f"{label}: straight line fitted to {len(pts)} runs (residual SD {sd:.2f} px); "
                            f"interval 2 SD + half the line width + y misfit {cal.misy:.3f}"})
    return res


H_GUESS = 800.0


def points(image, shape, fill, label, pad=2.0):
    """The markers of one shape and fill, as calibrated readings sorted by EM. The interval
    is the centring uncertainty (`pad` px) plus the calibration misfit."""
    cal, ms = markers(image)
    res = []
    for d in ms:
        if d["shape"] != shape or d["fill"] != fill:
            continue
        c, r = d["px"]
        x, y = cal.xy(c, r)
        if not (-165 < x < 75 and -11 < y < 11):
            continue
        dy = pad * abs(cal.sy) + cal.misy
        res.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c, r],
                    "px_lo": r - pad - cal.misy / abs(cal.sy), "px_hi": r + pad + cal.misy / abs(cal.sy),
                    "note": f"{label}: centre of the {fill} {shape} ({d['size']:.0f} px); x read at "
                            f"{x:.1f} mv (x misfit {cal.misx:.2f} mv); interval {pad} px centring + y misfit {cal.misy:.3f}"})
    res.sort(key=lambda p: p["x"])
    return res
