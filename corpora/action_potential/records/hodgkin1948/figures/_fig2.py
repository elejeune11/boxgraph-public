"""Text-fig. 2 (p. 7): recovery curves, excitability (%) against the interval between two shocks (ms).

Shared by the fig2_* readings. Everything is found in the image:
- the scan is tilted and slightly sheared: the x axis (the long line at the bottom) and the y axis
  (the long line at the left) are each fitted as a straight line through their centres, and a point
  is carried to each axis parallel to the other axis before it is converted;
- x ticks are the marks standing up from the x axis (every 1 ms, longer at 0, 5, ..., 25; the
  y axis is x = 0), fitted to value = (position along the axis - origin) / step;
- y ticks are the marks standing to the right of the y axis (every 10 %; the x axis is y = 0);
- curves are followed column by column from a seed (boxgraph.digitize.trace) in the dark mask with
  the markers' interiors kept (they lie on the curves);
- filled dots (curve b) are what is left of the dark mask after an opening wider than a line;
- open circles (curve a) are the white rings enclosed by a dark circle around a central dot.
"""
import math

import numpy as np
from scipy import ndimage

from boxgraph import digitize as D


def _runs(v):
    v = np.concatenate([[0], np.asarray(v, int), [0]])
    d = np.diff(v)
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _fit(cands, origin, step):
    """pixel = a + b * value for evenly spaced tick candidates, the origin pixel included."""
    c = np.asarray(sorted(cands), float)
    gaps = np.diff(c)
    b = float(np.median(gaps[gaps > 0.5 * np.median(gaps)]))
    a = float(origin)
    for it in range(6):
        k = np.round((c - a) / b)
        keep = np.abs(c - (a + b * k)) < (0.25 * b if it < 3 else 8)
        A = np.vstack([np.ones(keep.sum()), k[keep]]).T
        (a, b), *_ = np.linalg.lstsq(A, c[keep], rcond=None)
    k = np.round((c - a) / b)
    res = c[keep] - (a + b * k[keep])
    return a, b / step, float(np.sqrt(np.mean(res ** 2))), float(np.max(np.abs(res))), int(keep.sum())


class Fig:
    def __init__(self, image):
        img = np.asarray(image)
        self.gray = img[..., :3].astype(float).mean(axis=2)
        self.dark = self.gray < 128
        d = self.dark
        H, W = d.shape
        self.H, self.W = H, W
        # x axis: in each column of the lowest fifth, the lowest short run (the axis, under any tick)
        xs, ys, ws = [], [], []
        xr = int(0.8 * H) + int(np.argmax(d[int(0.8 * H):, :].sum(axis=1)))  # the axis's mean row
        for c in range(int(0.1 * W), int(0.95 * W), 10):
            rr = [(p, q) for p, q in _runs(d[int(0.8 * H):, c]) if 6 <= q - p + 1 <= 40
                  and abs(int(0.8 * H) + 0.5 * (p + q) - xr) < 45]
            if rr:
                p, q = max(rr, key=lambda t: t[1] - t[0])
                xs.append(c)
                ys.append(int(0.8 * H) + 0.5 * (p + q))
                ws.append(q - p + 1)
        xs, ys = np.array(xs, float), np.array(ys, float)
        xl = np.polyfit(xs, ys, 1)
        ok = np.abs(ys - np.polyval(xl, xs)) < 6
        self.xl = np.polyfit(xs[ok], ys[ok], 1)  # row = f(col)
        self.xw = float(np.median(np.array(ws)[ok]))
        # y axis: in each row, the leftmost dark run of axis width within the left tenth
        rs, cs, cw = [], [], []
        yc = int(0.03 * W) + int(np.argmax(d[:int(0.85 * H), int(0.03 * W):int(0.12 * W)].sum(axis=0)))
        for r in range(int(0.05 * H), int(0.85 * H), 10):
            rr = [(p, q) for p, q in _runs(d[r, int(0.03 * W):int(0.12 * W)]) if 6 <= q - p + 1 <= 40
                  and abs(int(0.03 * W) + 0.5 * (p + q) - yc) < 30]
            if rr:
                p, q = rr[0]
                rs.append(r)
                cs.append(int(0.03 * W) + 0.5 * (p + q))
                cw.append(q - p + 1)
        rs, cs = np.array(rs, float), np.array(cs, float)
        yl = np.polyfit(rs, cs, 1)
        ok = np.abs(cs - np.polyval(yl, rs)) < 6
        self.yl = np.polyfit(rs[ok], cs[ok], 1)  # col = g(row)
        self.yw = float(np.median(np.array(cw)[ok]))
        # top of the frame: in each column of the top tenth, the first short dark run. The scan is
        # not rigidly tilted (the frame's top edge is nearly level, the x axis is not), so a
        # horizontal line's tilt is interpolated between these two lines by its height.
        ts, tr = [], []
        for c in range(int(0.1 * W), int(0.95 * W), 10):
            rr = [(p, q) for p, q in _runs(d[:int(0.1 * H), c]) if 6 <= q - p + 1 <= 40]
            if rr:
                ts.append(c)
                tr.append(0.5 * (rr[0][0] + rr[0][1]))
        ts, tr = np.array(ts, float), np.array(tr, float)
        tl = np.polyfit(ts, tr, 1)
        ok = np.abs(tr - np.polyval(tl, ts)) < 6
        self.tl = np.polyfit(ts[ok], tr[ok], 1)
        # origin: where the axes meet
        r0 = np.polyval(self.xl, np.polyval(self.yl, H * 0.9))
        for _ in range(5):
            c0 = np.polyval(self.yl, r0)
            r0 = np.polyval(self.xl, c0)
        self.c0, self.r0 = float(c0), float(r0)
        # x ticks: a band just above the axis, followed along the tilted axis
        cols = np.arange(int(self.c0) + 30, int(0.97 * W))
        band = np.array([d[int(round(np.polyval(self.xl, c) - self.xw / 2 - 30)):
                           int(round(np.polyval(self.xl, c) - self.xw / 2 - 8)), c].all() for c in cols])
        xt = [cols[0] + 0.5 * (p + q) for p, q in _runs(band) if q - p < 30]
        # a tick's position along the axis: carry it to the axis parallel to the y axis
        xt = [self._along_x(c, np.polyval(self.xl, c)) for c in xt]
        self.ax, self.bx, self.xrms, self.xmax, self.nx = _fit(xt + [self.c0], self.c0, 1.0)
        # y ticks: a band just right of the y axis
        rows = np.arange(int(0.02 * H), int(self.r0) - 30)
        band = np.array([d[r, int(round(np.polyval(self.yl, r) + self.yw / 2 + 8)):
                            int(round(np.polyval(self.yl, r) + self.yw / 2 + 30))].all() for r in rows])
        yt = [rows[0] + 0.5 * (p + q) for p, q in _runs(band) if q - p < 30]
        yt = [self._along_y(np.polyval(self.yl, r), r) for r in yt]
        self.ay, self.by, self.yrms, self.ymax, self.ny = _fit(yt + [self.r0], self.r0, 10.0)
        self.by = -self.by  # the ticks were counted downward from the x axis; values rise upward
        self.top = float(min(yt)) - 0.4 * abs(self.by) * 10

    # carry a point to the x axis parallel to the y axis: the column where it lands
    def _along_x(self, c, r):
        slope_y = self.yl[0]  # d col / d row along the y axis
        return c - slope_y * (r - self.r0)

    # carry a point to the y axis parallel to the x axis: the row where it lands
    def _along_y(self, c, r):
        top, bot = np.polyval(self.tl, c), np.polyval(self.xl, c)
        f = (r - top) / (bot - top)
        return (1 - f) * np.polyval(self.tl, self.c0) + f * np.polyval(self.xl, self.c0)

    def to_val(self, c, r):
        return (self._along_x(c, r) - self.ax) / self.bx, (self._along_y(c, r) - self.ay) / self.by

    def col_at(self, x, r):
        return self.ax + self.bx * x + self.yl[0] * (r - self.r0)

    def interior(self):
        m = self.dark.copy()
        H, W = m.shape
        for c in range(W):
            m[int(np.polyval(self.xl, c) - self.xw / 2 - 40):, c] = False
        for r in range(H):
            m[r, :int(np.polyval(self.yl, r) + self.yw / 2 + 40)] = False
        # above the frame's top edge and the ticks hanging from it (never a negative index)
        top_edge = max(np.polyval(self.tl, 0), np.polyval(self.tl, W)) + self.xw / 2 + 40
        m[:max(int(self.top), int(top_edge), 0), :] = False
        m[:, int(0.975 * W):] = False
        return m

    def calib_note(self):
        return (f"top edge slope {self.tl[0]:.4f}, x axis slope {self.xl[0]:.4f}, interpolated; "
                f"x: {self.nx} ticks every 1 ms, rms {self.xrms:.1f} px, max {self.xmax:.1f} px, "
                f"{self.bx:.1f} px/ms; y: {self.ny} ticks every 10 %, rms {self.yrms:.1f} px, "
                f"max {self.ymax:.1f} px, {abs(self.by):.1f} px/%")

    def cal_px(self):
        return max(self.yrms, 0.5)

    # ------------------------------------------------------------------ markers
    def filled_dots(self):
        m = self.interior()
        op = ndimage.binary_opening(m, structure=np.ones((27, 27), bool))
        lab, n = ndimage.label(op)
        out = []
        for i, sl in enumerate(ndimage.find_objects(lab), start=1):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if 45 <= h <= 90 and 45 <= w <= 90 and 0.7 < h / w < 1.4:
                cy, cx = ndimage.center_of_mass(lab == i)
                out.append((float(cx), float(cy), 0.5 * max(h, w)))
        return sorted(out)

    def open_circles(self):
        m = self.interior()
        filled = ndimage.binary_fill_holes(m)
        holes = filled & ~m
        lab, n = ndimage.label(holes)
        out = []
        for i, sl in enumerate(ndimage.find_objects(lab), start=1):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            area = int((lab[sl] == i).sum())
            if 20 <= h <= 70 and 20 <= w <= 70 and 0.7 < h / w < 1.4 and area > 200:
                inner = ndimage.binary_fill_holes(lab[sl] == i) & ~(lab[sl] == i)
                if inner.sum() < 10:  # the open circles have a dot in their centre
                    continue
                cy, cx = ndimage.center_of_mass(lab == i)
                out.append((float(cx), float(cy), 0.5 * max(h, w) + 8))
        return sorted(out)

    def read_markers(self, ms, what):
        res = []
        for cx, cy, rad in ms:
            x, y = self.to_val(cx, cy)
            e_px = 2 * math.sqrt(3.0 ** 2 + self.cal_px() ** 2)
            e = e_px / abs(self.by)
            res.append({"x": float(x), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                        "px": [cx, cy], "px_lo": cy + e_px, "px_hi": cy - e_px,
                        "note": f"{what} centre; {self.calib_note()}"})
        return res

    # ------------------------------------------------------------------ curves
    def seed_px(self, x, y):
        """The pixel of a seed given in axis values (for a seed chosen by its position on the axes)."""
        r0 = self.ay + self.by * y  # the row at the y axis
        c = self.col_at(x, r0)
        top0, bot0 = np.polyval(self.tl, self.c0), np.polyval(self.xl, self.c0)
        f = (r0 - top0) / (bot0 - top0)
        r = (1 - f) * np.polyval(self.tl, c) + f * np.polyval(self.xl, c)
        return self.col_at(x, r), r

    def read_steep(self, at, seed, y_lo, y_hi, what):
        """A steep, rising stretch of a curve (the feet of the recovery curves), where a column
        cuts the line along its length: the curve is followed row by row (boxgraph.digitize.trace
        on the transposed mask) from a seed given in axis values, kept between y_lo and y_hi, and
        rows where the line merges with a marker or the dashed 100 % line are left out. y at each
        requested x is interpolated along the traced line; its interval is the spread of y over
        x +/- (half the line width and the calibration misfit, doubled), widened by the y misfit."""
        m = self.interior()
        sc, sr = self.seed_px(*seed)
        path = D.trace(m.T, (sr, sc), max_gap=12)
        pts = []
        for r, (centre, half, amb) in sorted(path.items()):
            if amb:
                continue
            x, y = self.to_val(centre, r)
            if y_lo <= y <= y_hi:
                pts.append((x, y, centre, r))
        pts.sort()
        X = np.array([p[0] for p in pts])
        Y = np.array([p[1] for p in pts])
        # keep a monotone rising line (a stray run would break the interpolation)
        keep = np.ones(len(X), bool)
        best = -np.inf
        for i in range(len(Y)):
            if Y[i] < best - 0.5:
                keep[i] = False
            else:
                best = max(best, Y[i])
        X, Y = X[keep], Y[keep]
        C = np.array([p[2] for p in pts])[keep]
        R = np.array([p[3] for p in pts])[keep]
        ex = 2 * math.sqrt((self.xw / 2) ** 2 + self.cal_px() ** 2) / self.bx
        ey = 2 * self.cal_px() / abs(self.by)
        res = []
        for x in at:
            x = float(x)
            if len(X) < 2 or not (X[0] <= x <= X[-1]):
                res.append({"x": x, "y": None, "note": f"{what}: outside the traced stretch"})
                continue
            y = float(np.interp(x, X, Y))
            lo = float(np.interp(max(x - ex, X[0]), X, Y)) - ey
            hi = float(np.interp(min(x + ex, X[-1]), X, Y)) + ey
            c, r = float(np.interp(x, X, C)), float(np.interp(x, X, R))
            res.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [c, r],
                        "px_lo": r + (y - lo) * abs(self.by), "px_hi": r - (hi - y) * abs(self.by),
                        "note": f"{what}, traced row by row ({len(X)} rows, rows merged with a marker "
                                f"or the dashed line left out); {self.calib_note()}"})
        return res

    def read_curve(self, at, segments, what):
        """segments: [(x_lo, x_hi, (seed_x, seed_y)), ...]; each stretch of the curve between two
        crossings is followed from its own seed (a point on it given in axis values, turned into
        a pixel by the calibration), so a crossing cannot carry the trace onto the other line."""
        m = self.interior()
        paths = [(lo, hi, D.trace(m, self.seed_px(*sd), max_gap=40)) for lo, hi, sd in segments]
        lw = self.xw  # the drawn lines are about as thick as the axes
        res = []
        for x in at:
            x = float(x)
            seg = [p for lo, hi, p in paths if lo <= x <= hi]
            if not seg:
                res.append({"x": x, "y": None, "note": f"{what} is not drawn here, or crosses another line"})
                continue
            path = seg[0]
            c = self.col_at(x, self.r0)
            got = None
            for _ in range(3):
                near = [q for q in path if abs(q - c) <= 3]
                if not near:
                    got = None
                    break
                k = min(near, key=lambda q: abs(q - c))
                got = path[k]
                c = self.col_at(x, got[0])
            if got is None:
                res.append({"x": x, "y": None, "note": f"{what} not found at this column"})
                continue
            centre, half, amb = got
            y = self.to_val(c, centre)[1]
            # half-height of the run (long where the curve is steep or merges with a marker or
            # another line), half the line width, and the calibration misfit
            e_px = 2 * math.sqrt(max(half - lw / 2, 0) ** 2 + (lw / 2) ** 2 + self.cal_px() ** 2)
            e_px = max(e_px, half + 2 * self.cal_px())
            e = e_px / abs(self.by)
            note = f"{what}; run half-height {half:.0f} px; {self.calib_note()}"
            if amb:
                note += "; merged with another line or a marker here: centre from the curve's slope"
            res.append({"x": x, "y": float(y), "lo": float(y - e), "hi": float(y + e),
                        "px": [float(c), float(centre)], "px_lo": float(centre + e_px), "px_hi": float(centre - e_px),
                        "note": note})
        return res
