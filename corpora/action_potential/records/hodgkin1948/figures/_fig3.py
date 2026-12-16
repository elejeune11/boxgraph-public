"""Text-fig. 3a and b (p. 9): log10(current/rheobase) against response time (curve 1, open circles
with a central dot) and first repetition interval (curve 2, filled dots), two class 1 axons.
Panel a is drawn as an inset inside panel b.

Shared by the fig3* readings. Everything is found in the image:
- the y axis (the long vertical line at the left of the panel) and the x axis (the long horizontal
  line at the bottom) are each fitted as a straight line through their centres; the scan is tilted,
  so a point is carried to each axis parallel to the other axis before it is converted;
- ticks stand inward from the axes (to the right of the y axis, up from the x axis). y ticks are
  every 0.1; the zero tick is the one much longer than the others (the x axis itself lies below
  zero). x ticks are every 10 ms; the y axis is x = 0;
- open circles are white rings enclosed by a dark circle around a central dot; filled dots are
  what is left of the dark mask after an opening wider than a drawn line;
- the ticks on the panel's right-hand frame (pointing left) are converted with the same
  calibration as a check of the tilt correction; their misfit widens every interval.
"""
import math

import numpy as np
from scipy import ndimage


def _runs(v):
    v = np.concatenate([[0], np.asarray(v, int), [0]])
    d = np.diff(v)
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _fit_ticks(pos, origin):
    """value index k = round((pos - origin)/step); fit pos = a + b k by least squares."""
    pos = np.asarray(sorted(pos), float)
    gaps = np.diff(np.concatenate([[origin], pos]))
    b = float(np.median(gaps[gaps > 20]))
    a = float(origin)
    for _ in range(5):
        k = np.round((pos - a) / b)
        A = np.vstack([np.ones(len(pos)), k]).T
        (a, b), *_ = np.linalg.lstsq(A, pos, rcond=None)
    k = np.round((pos - a) / b)
    res = pos - (a + b * k)
    return a, b, float(np.sqrt(np.mean(res ** 2))), float(np.max(np.abs(res))), len(pos)


class Panel:
    def __init__(self, image, ycol_range, xrow_range, xstep=10.0, ystep=0.1, right_col_range=None,
                 exclude=(), right_rows=(0.0, 1.0), top_label=None):
        """ycol_range, xrow_range: fractions of the image where the y and x axes lie (the axes
        are the longest lines there). exclude: rectangles (c0, r0, c1, r1) in fractions of the
        image whose markers belong to another panel or the legend."""
        img = np.asarray(image)
        gray = img[..., :3].astype(float).mean(axis=2)
        d = gray < 128
        self.dark = d
        H, W = d.shape
        self.H, self.W = H, W
        self.exclude = [(c0 * W, r0 * H, c1 * W, r1 * H) for c0, r0, c1, r1 in exclude]
        # --- y axis: the column of most ink within the given band, then its centre row by row
        c_lo, c_hi = int(ycol_range[0] * W), int(ycol_range[1] * W)
        r_lo, r_hi = int(xrow_range[0] * H), int(xrow_range[1] * H)
        xr = r_lo + int(np.argmax(d[r_lo:r_hi, :].sum(axis=1)))
        yc = c_lo + int(np.argmax(d[:xr, c_lo:c_hi].sum(axis=0)))
        rows, cols, wid = [], [], []
        for r in range(int(0.03 * H), xr - 60, 8):
            rr = [(p, q) for p, q in _runs(d[r, yc - 45:yc + 45]) if 6 <= q - p + 1 <= 40]
            if rr:
                p, q = min(rr, key=lambda t: abs(yc - 45 + 0.5 * (t[0] + t[1]) - yc))
                rows.append(r)
                cols.append(yc - 45 + 0.5 * (p + q))
                wid.append(q - p + 1)
        rows, cols = np.array(rows, float), np.array(cols, float)
        ok = np.ones(len(rows), bool)
        for _ in range(3):
            yl = np.polyfit(rows[ok], cols[ok], 1)
            ok = np.abs(cols - np.polyval(yl, rows)) < 5
        self.yl = np.polyfit(rows[ok], cols[ok], 1)  # col = f(row)
        self.yw = float(np.median(np.array(wid)[ok]))
        self.y_axis_rms = float(np.sqrt(np.mean((cols[ok] - np.polyval(self.yl, rows[ok])) ** 2)))
        # --- x axis
        cs, rs, ws = [], [], []
        for c in range(int(yc) + 60, int(0.97 * W), 8):
            rr = [(p, q) for p, q in _runs(d[xr - 45:xr + 45, c]) if 6 <= q - p + 1 <= 40]
            if rr:
                p, q = min(rr, key=lambda t: abs(xr - 45 + 0.5 * (t[0] + t[1]) - xr))
                cs.append(c)
                rs.append(xr - 45 + 0.5 * (p + q))
                ws.append(q - p + 1)
        cs, rs = np.array(cs, float), np.array(rs, float)
        ok = np.ones(len(cs), bool)
        for _ in range(3):
            xl = np.polyfit(cs[ok], rs[ok], 1)
            ok = np.abs(rs - np.polyval(xl, cs)) < 5
        self.xl = np.polyfit(cs[ok], rs[ok], 1)  # row = g(col)
        self.xw = float(np.median(np.array(ws)[ok]))
        self.x_axis_rms = float(np.sqrt(np.mean((rs[ok] - np.polyval(self.xl, cs[ok])) ** 2)))
        self.x_end = float(cs[ok].max())
        # --- origin: where the axes meet
        r0 = float(xr)
        for _ in range(6):
            c0 = np.polyval(self.yl, r0)
            r0 = np.polyval(self.xl, c0)
        self.c0, self.r0 = float(c0), float(r0)
        # --- y ticks: rows where a band right of the axis is dark all along
        ytk = []
        lengths = []
        for r in range(int(0.01 * H), int(self.r0) - 40):
            c = np.polyval(self.yl, r) + self.yw / 2
            seg = d[r, int(c + 6):int(c + 34)]
            ytk.append(bool(seg.all()))
        runs = [(p, q) for p, q in _runs(ytk) if 4 <= q - p + 1 <= 30]
        cands = []
        for p, q in runs:
            r = int(0.01 * H) + 0.5 * (p + q)
            c = np.polyval(self.yl, r) + self.yw / 2
            row = d[int(round(r)), int(c):int(c) + 600]
            L = 0
            while L < len(row) and row[L:L + 4].any():
                L += 1
            if L >= 600:  # the top of the frame, not a tick
                continue
            lengths.append(L)
            cands.append(r)
        cands, lengths = np.array(cands), np.array(lengths)
        z = int(np.argmax(lengths))  # the zero tick is the longest
        self.zero_tick_len = float(lengths[z])
        self.other_tick_len = float(np.median(np.delete(lengths, z)))
        ry0 = float(cands[z])
        # carry tick rows to the column of the origin, parallel to the x axis
        carried = [self._row_at_yaxis(np.polyval(self.yl, r), r) for r in cands]
        ry0 = self._row_at_yaxis(np.polyval(self.yl, ry0), ry0)
        up = [ry0 - r for r in carried if ry0 - r > 20]
        self.ytick_rows = sorted(up)
        a, b, self.yrms, self.ymax, self.ny = _fit_ticks(up, 0.0)
        self.ya, self.yb = ry0 - a, b / ystep  # row = ya - yb*value
        self.ny += 1
        # --- x ticks: columns where a band above the axis is dark all along
        xtk = []
        cols = np.arange(int(self.c0) + 40, int(min(self.x_end, 0.99 * W)))
        for c in cols:
            r = np.polyval(self.xl, c) - self.xw / 2
            xtk.append(bool(d[int(r - 34):int(r - 6), c].all()))
        xc = [cols[0] + 0.5 * (p + q) for p, q in _runs(xtk) if 4 <= q - p + 1 <= 30]
        xc = [self._col_at_xaxis(c, np.polyval(self.xl, c)) for c in xc]
        self.xtick_cols = [c - self.c0 for c in xc]
        a, b, self.xrms, self.xmax, self.nx = _fit_ticks([c - self.c0 for c in xc], 0.0)
        self.xa, self.xb = self.c0 + a, b / xstep  # col = xa + xb*value
        self.nx += 1
        # --- check: ticks on the right-hand frame, pointing left
        self.right_dev = 0.0
        self.n_right = 0
        self.right_ticks = []
        if right_col_range is not None:
            rc_lo, rc_hi = int(right_col_range[0] * W), int(right_col_range[1] * W)
            rc = rc_lo + int(np.argmax(d[:int(self.r0), rc_lo:rc_hi].sum(axis=0)))
            rk = []
            for r in range(int(0.01 * H), int(self.r0) - 40):
                seg = d[r, rc - 40:rc - 14]
                rk.append(bool(seg.all()))
            devs = []
            for p, q in _runs(rk):
                if 4 <= q - p + 1 <= 30:
                    r = int(0.01 * H) + 0.5 * (p + q)
                    if not right_rows[0] * H <= r <= right_rows[1] * H:
                        continue
                    if d[int(round(r)), rc - 300:rc - 14].all():  # the top of the frame, not a tick
                        continue
                    v = self.to_val(rc, r)[1]
                    devs.append(abs(v - round(v / ystep) * ystep) * self.yb)
                    self.right_ticks.append((float(rc), float(r), float(v)))
            if devs:
                self.right_dev = float(np.sqrt(np.mean(np.square(devs))))
                self.n_right = len(devs)
        # --- the highest regular tick, and the frame's top edge above the y axis. Where a label is
        # printed at the frame's top corner off the regular spacing (top_label), a marker above the
        # highest tick has two readings: by the ticks, and by that label placed at the frame's top.
        self.y_top_tick = round(max(self.ytick_rows) / (self.yb * ystep)) * ystep
        self.top_label = top_label
        cc = int(np.polyval(self.yl, 0.05 * H) + self.yw / 2 + 60)
        rr = [(p, q) for p, q in _runs(d[:int(0.1 * H), cc]) if 4 <= q - p + 1 <= 40]
        self.frame_row = 0.5 * (rr[0][0] + rr[0][1]) if rr else None

    # carry a point to the y axis parallel to the x axis: the row where it lands
    def _row_at_yaxis(self, c, r):
        return r - self.xl[0] * (c - self.c0)

    # carry a point to the x axis parallel to the y axis: the column where it lands
    def _col_at_xaxis(self, c, r):
        return c - self.yl[0] * (r - self.r0)

    def to_val(self, c, r):
        x = (self._col_at_xaxis(c, r) - self.xa) / self.xb
        y = (self.ya - self._row_at_yaxis(c, r)) / self.yb
        return float(x), float(y)

    def cal_px(self):
        return math.sqrt(max(self.yrms, 0.5) ** 2 + self.right_dev ** 2)

    def calib_note(self):
        return (f"x axis slope {self.xl[0]:.4f}, y axis slope {self.yl[0]:.4f}; x: {self.nx} ticks every "
                f"10 ms, rms {self.xrms:.1f} px, max {self.xmax:.1f} px, {self.xb:.1f} px/ms; y: {self.ny} "
                f"ticks every 0.1 (zero tick {self.zero_tick_len:.0f} px long, others "
                f"{self.other_tick_len:.0f} px), rms {self.yrms:.1f} px, max {self.ymax:.1f} px, "
                f"{self.yb:.0f} px per unit; right-frame ticks ({self.n_right}) off by rms "
                f"{self.right_dev:.1f} px")

    def interior(self):
        m = self.dark.copy()
        for r in range(self.H):
            m[r, :int(np.polyval(self.yl, r) + self.yw / 2 + 40)] = False
        for c in range(self.W):
            m[int(np.polyval(self.xl, c) - self.xw / 2 - 40):, c] = False
        return m

    def _excluded(self, cx, cy):
        return any(c0 <= cx <= c1 and r0 <= cy <= r1 for c0, r0, c1, r1 in self.exclude)

    def open_circles(self):
        """Clean circles: the white ring around the central dot, centre of the filled ring.
        A circle half covered by a filled dot of curve 2 leaves a white crescent with no dot in
        it: its centre is found by fitting a circle of the clean circles' inner radius to the
        crescent's edge (robustly, so the edge of the covering dot is dropped)."""
        m = self.interior()
        holes = ndimage.binary_fill_holes(m) & ~m
        lab, n = ndimage.label(holes)
        out, partial, radii = [], [], []
        self.partial_log = []
        for i, sl in enumerate(ndimage.find_objects(lab), start=1):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            area = int((lab[sl] == i).sum())
            if not (15 <= h <= 75 and 15 <= w <= 75 and area > 120):
                continue
            filled = ndimage.binary_fill_holes(lab == i)
            inner = filled[sl] & ~(lab[sl] == i)
            cy, cx = ndimage.center_of_mass(filled)
            if self._excluded(cx, cy):
                continue
            if inner.sum() >= 10 and 0.7 < h / w < 1.4 and area > 250:  # a dot in the centre
                out.append((float(cx), float(cy), 0.5 * max(h, w), 3.0, ""))
                radii.append(math.sqrt(filled.sum() / math.pi))
            else:
                partial.append(lab == i)
        if radii:
            R = float(np.median(radii))
            for reg in partial:
                edge = reg & ~ndimage.binary_erosion(reg)
                ys, xs = np.nonzero(edge)
                if len(xs) < 20:
                    continue
                cx, cy = xs.mean(), ys.mean()
                keep = np.ones(len(xs), bool)
                for _ in range(15):
                    # fixed-radius circle: move the centre to reduce the radial residuals
                    dx, dy = xs[keep] - cx, ys[keep] - cy
                    rr = np.hypot(dx, dy) + 1e-9
                    res = rr - R
                    cx += float(np.mean(res * dx / rr))
                    cy += float(np.mean(res * dy / rr))
                    allres = np.abs(np.hypot(xs - cx, ys - cy) - R)
                    keep = allres < max(3.0, 2.5 * float(np.median(allres)))
                rms = float(np.sqrt(np.mean((np.hypot(xs[keep] - cx, ys[keep] - cy) - R) ** 2)))
                frac = keep.sum() / (2 * math.pi * R)  # how much of the inner circle is seen
                self.partial_log.append((round(cx), round(cy), round(rms, 2), round(frac, 2)))
                if rms < 3.5 and frac > 0.4 and not self._excluded(cx, cy):
                    err = 3.0 + 2 * rms + (1 - min(frac, 1.0)) * 6.0
                    out.append((float(cx), float(cy), R, err,
                                f"partly covered by a filled dot: circle of radius {R:.0f} px fitted to "
                                f"{100 * min(frac, 1):.0f} % of its inner edge, rms {rms:.1f} px"))
        return sorted(out)

    def filled_dots(self, size=31):
        """Filled dots survive an opening by a disk wider than the drawn lines and than the rings
        of the open circles. A dot whose blob is not round (merged with a line or a touching
        circle) gets a wider interval: half the difference between its height and width."""
        m = self.interior()

        def opened(sz):
            yy, xx = np.mgrid[-sz // 2 + 1:sz // 2 + 1, -sz // 2 + 1:sz // 2 + 1]
            return ndimage.binary_opening(m, structure=xx ** 2 + yy ** 2 <= (sz // 2) ** 2)

        op = opened(size)
        # a whole dot also survives a disk wider than two drawn lines side by side; a dot that
        # does not is accepted only beside an open circle, whose white interior hides part of it
        big = opened(45)
        circles = [(c[0], c[1]) for c in self.open_circles()]
        lab, n = ndimage.label(op)
        blobs = []
        for i, sl in enumerate(ndimage.find_objects(lab), start=1):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if 35 <= h <= 110 and 35 <= w <= 110 and 0.6 < h / w < 1.6:
                cy, cx = ndimage.center_of_mass(lab == i)
                whole = bool((big & (lab == i)).any())
                beside = any(math.hypot(cx - a, cy - b) < 80 for a, b in circles)
                if not self._excluded(cx, cy) and (whole or beside):
                    blobs.append((float(cx), float(cy), h, w))
        clean = [0.5 * (h + w) for _, _, h, w in blobs if abs(h - w) <= 4]
        D = float(np.median(clean)) if clean else 55.0  # a dot's diameter, from the round ones
        out = []
        for cx, cy, h, w in blobs:
            # a blob partly hidden or merged: its centre may be off by half its misshape
            mis = max(abs(h - w), D - min(h, w), max(h, w) - D)
            err = 3.0 + 0.5 * max(mis, 0.0)
            extra = (f"blob {w} x {h} px against a round dot of {D:.0f} px: partly hidden by an open "
                     f"circle or merged with a line" if mis > 8 else "")
            out.append((cx, cy, 0.5 * max(h, w), err, extra))
        return sorted(out)

    def read_markers(self, ms, what):
        res = []
        for mk in ms:
            cx, cy, _, ec, extra = mk
            x, y = self.to_val(cx, cy)
            # marker centre (ec px), calibration misfit, doubled for 95 %
            e_py = 2 * math.sqrt(ec ** 2 + self.cal_px() ** 2)
            e_px = 2 * math.sqrt(ec ** 2 + max(self.xrms, 0.5) ** 2)
            note = f"{what} centre"
            if extra:
                note += "; " + extra
            lo, hi = y - e_py / self.yb, y + e_py / self.yb
            if (self.top_label is not None and self.frame_row is not None
                    and y > self.y_top_tick + 0.5 * 0.1):
                r_tick = self.ya - self.yb * self.y_top_tick
                r_frame = self._row_at_yaxis(np.polyval(self.yl, self.frame_row), self.frame_row)
                f = (r_tick - self._row_at_yaxis(cx, cy)) / (r_tick - r_frame)
                alt = self.y_top_tick + f * (self.top_label - self.y_top_tick)
                hi = max(hi, alt + e_py / self.yb)
                lo = min(lo, alt - e_py / self.yb)
                note += (f"; above the highest tick ({self.y_top_tick:.1f}), where the label "
                         f"{self.top_label} is printed at the frame's top corner although the regular "
                         f"tick spacing puts the frame at {self.to_val(cx, self.frame_row)[1]:.3f}: read "
                         f"by the ticks; taken as {alt:.3f} if the label marks the frame, and the "
                         f"interval spans both")
            res.append({"x": x, "y": y, "lo": lo, "hi": hi,
                        "px": [cx, cy], "px_lo": cy + (y - lo) * self.yb, "px_hi": cy - (hi - y) * self.yb,
                        "note": f"{note}; x within +/- {e_px / self.xb:.2f} ms; {self.calib_note()}"})
        return sorted(res, key=lambda d: d["x"])
