"""Fig. 1 (p. 4): records of preparation 116-Af. Top row: action potentials (AP); below, the
membrane current during clamp steps to EM = -155, -45, -25, -5 and +15 mv (labels at the
extreme left, outside the crop). Column A before, B in tetrodotoxin 3 x 10^-8 gm/ml, C after
washing.

Calibration. The figure has no axes, only scale bars at the right: a vertical bar labelled
100 mv beside the AP row and a vertical bar labelled 10 ma/cm^2 beside the first current row.
Each bar is found as the longest vertical dark run in the right-hand tenth of the crop
(two separate runs, the upper the voltage bar); its length in pixels is the scale. Its ends
are uncertain by about half a line width each, which with the bar length gives the
calibration misfit (relative). No zero of current or voltage is drawn: every value is a
displacement from the trace's own baseline, the short flat segment drawn before the step
(before the stimulus for the AP), which is the holding current (or the resting potential).

Traces. The crop is cut into the six rows of records by blank horizontal bands, and each row
into the three columns by blank vertical bands. In a current record the pre-step segment is the
leftmost run of dark columns; the record during the step is the next run of dark columns
(starting with the capacitative surge), and the post-step tail follows after a gap. The trace's
row in a column is the centre of its lowest dark run (the trace is a single line; the surge is a
vertical line above or below it). Read:
  late: the trace's mean row over the last 6% of the step record (end of the step);
  early: the lowest point of the trace's lower edge in the first 35% of the step record,
         after the first 1.5% (the surge), moved up by half the line width.
Up is outward current, as in Fig. 2 (outward positive), and up is depolarization in the AP.
"""
import numpy as np

EMS = [-155.0, -45.0, -25.0, -5.0, 15.0]   # the clamp potentials printed at the left, top to bottom
BAR_MV = 100.0
BAR_MA = 10.0


def dark(image):
    g = image[..., :3].mean(axis=2) if image.ndim == 3 else image
    return g < 128


def _runs(v):
    v = np.r_[False, np.asarray(v, bool), False].astype(int)
    d = np.diff(v)
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def _bands(profile, min_gap, min_len):
    """Runs of non-empty positions, merged across gaps shorter than min_gap."""
    out = []
    for a, b in _runs(profile > 0):
        if out and a - out[-1][1] < min_gap:
            out[-1][1] = b
        else:
            out.append([a, b])
    return [(a, b) for a, b in out if b - a >= min_len]


class Fig1:
    def __init__(self, image):
        m = dark(image)
        self.m = m
        H, W = m.shape
        # scale bars: vertical runs in the right tenth
        best = []
        for c in range(int(0.82 * W), W):
            for a, b in _runs(m[:, c]):
                if b - a > 150:
                    best.append((b - a, c, a, b))
        best.sort(reverse=True)
        bars = []
        for L, c, a, b in best:
            if all(abs(a - x[2]) > 60 for x in bars):
                bars.append((L, c, a, b))
        bars = sorted(bars[:2], key=lambda t: t[2])
        assert len(bars) == 2, bars
        self.bars = bars
        self.right = min(t[1] for t in bars) - 25   # traces lie left of the bars
        # line width: median length of vertical runs through flat trace segments
        self.lw = self._line_width()
        Lv, Li = bars[0][0], bars[1][0]
        self.s_mv = BAR_MV / Lv      # mv per px
        self.s_ma = BAR_MA / Li      # ma/cm^2 per px
        self.rel_mv = self.lw / Lv   # half a line width at each end
        self.rel_ma = self.lw / Li
        # rows of records: blank bands across the trace area
        # (a row crossed only by the dotted surge lines, under 40 dark px, counts as blank)
        rows = _bands(np.maximum(m[:, :self.right].sum(1) - 40, 0), 40, 30)
        # the 5 msec bar and its label make a seventh band at the bottom
        assert len(rows) >= 6, rows
        rows = rows[:6]
        self.rows = rows
        # columns: blank vertical bands, from the current rows (the AP row has the letters)
        prof = m[rows[1][0]:rows[-1][1], :self.right].sum(0)
        cols = _bands(prof, 150, 300)
        assert len(cols) == 3, cols
        self.cols = cols

    def _line_width(self):
        m = self.m
        lens = []
        H, W = m.shape
        for c in range(0, self.right, 7):
            for a, b in _runs(m[:, c]):
                if 4 <= b - a <= 30:
                    lens.append(b - a)
        return float(np.median(lens))

    def cell(self, i, j):
        """A record's box: its band widened to halfway to the neighbouring bands."""
        (r0, r1), (c0, c1) = self.rows[i], self.cols[j]
        top = 0 if i == 0 else (self.rows[i - 1][1] + r0) // 2
        bot = (r1 + self.rows[i + 1][0]) // 2 if i + 1 < len(self.rows) else r1 + 120
        return int(top), int(min(bot, self.m.shape[0])), c0, c1

    def _segments(self, sub):
        """Runs of dark columns in a record, merged over gaps shorter than 12 px."""
        return _bands(sub.sum(0), 12, 8)

    def _main(self, sub, c):
        """The trace in column c: its longest dark run no longer than 60 px (the scan also
        shows a faint thin double of some traces, and the dotted surge lines), as
        (centre row, bottom row), or None."""
        rs = [(b - a, a, b) for a, b in _runs(sub[:, c]) if b - a <= 60]
        if not rs:
            return None
        _, a, b = max(rs)
        return (a + b - 1) / 2, b - 1

    def _step(self, sub):
        """Columns of the pre-step segment and of the step record: (pre_a, start, end), and
        the baseline row. The step starts where the trace first leaves the baseline row by more
        than 25 px (the capacitative surge, or the step itself); it ends where the trace jumps
        by more than 30 px between neighbouring columns, or stops, at least 400 px later."""
        W = sub.shape[1]
        pre_a = next(c for c in range(W) if sub[:, c].any())
        base_cols = []
        start = None
        for c in range(pre_a + 20, W):
            t = self._main(sub, c)
            if t is not None and base_cols and abs(t[0] - np.median(base_cols)) > 25 and c > pre_a + 80:
                start = c
                break
            if t is not None:
                base_cols.append(t[0])
        assert start is not None
        base = float(np.median([self._main(sub, c)[0] for c in range(pre_a + 20, start - 10) if self._main(sub, c)]))
        prev, miss, end = None, 0, None
        for c in range(start + 400, W):
            t = self._main(sub, c)
            if t is None:
                miss += 1
                if miss > 15:   # longer than a gap left by a time mark
                    end = c - miss
                    break
                continue
            if prev is not None and abs(t[0] - prev) > 30:
                end = c - 1
                break
            prev, miss = t[0], 0
        assert end is not None
        return pre_a, start, end, base

    def _early(self, sub, start, end, skip):
        """Lowest bottom edge of the trace from start + skip*n to start + 0.35 n."""
        n = end - start
        best = None
        for c in range(start + int(skip * n), start + int(0.35 * n)):
            t = self._main(sub, c)
            if t is not None and (best is None or t[1] > best[0]):
                best = (t[1], c)
        return best[0] - self.lw / 2 + 0.5, best[1]

    def current(self, i, j, which):
        """For record row i (1..5) and column j, which = 'late' or 'early': (y, row, column,
        baseline row, extra px of uncertainty, the other early reading's y or None)."""
        r0, r1, c0, c1 = self.cell(i, j)
        sub = self.m[r0:r1, c0:c1]
        _, start, end, base = self._step(sub)
        n = end - start
        other = None
        if which == "late":
            cs = range(end - int(0.06 * n), end - 3)
            rows = [self._main(sub, c)[0] for c in cs if self._main(sub, c)]
            r = float(np.mean(rows))
            spread = 2 * float(np.std(rows))
            c = (cs.start + cs.stop) / 2
        else:
            r, c = self._early(sub, start, end, 0.015)
            r2, _ = self._early(sub, start, end, 0.04)
            other = -(r2 - base) * self.s_ma
            spread = 0.0
        y = -(r - base) * self.s_ma     # up (smaller row) is outward, positive
        return y, r0 + r, c0 + c, r0 + base, spread, other

    def ap(self, j):
        r0, r1, c0, c1 = self.cell(0, j)
        # the AP row's band also holds the column letter: keep only the trace, the largest
        # connected dark component of the box
        from scipy import ndimage as ndi
        lab, _ = ndi.label(self.m[r0:r1, c0:c1], structure=np.ones((3, 3)))
        sizes = np.bincount(lab.ravel())
        sizes[0] = 0
        sub = lab == int(np.argmax(sizes))
        cols = np.nonzero(sub.any(0))[0]
        a, b = int(cols.min()), int(cols.max()) + 1
        # baseline: the first 8% of the trace (before the stimulus)
        k = max(10, (b - a) // 12)
        base = np.median([self._main(sub, c)[0] for c in range(a + 5, a + k) if self._main(sub, c)])
        # peak: the highest top edge of the trace
        top = None
        for c in range(a, b):
            rs = _runs(sub[:, c])
            if rs and (top is None or rs[0][0] < top[0]):
                top = (rs[0][0], c)
        r = top[0] + self.lw / 2 - 0.5
        return (base - r) * self.s_mv, r0 + r, c0 + top[1], r0 + base


def read_current(image, at, j, which, label):
    f = Fig1(image)
    out = []
    for xv in at:
        x = float(xv)
        i = 1 + int(np.argmin([abs(x - e) for e in EMS]))
        if abs(EMS[i - 1] - x) > 0.5:
            out.append({"x": x, "y": None, "note": f"{label}: no record at this potential"})
            continue
        if which == "early" and EMS[i - 1] < -100:
            out.append({"x": x, "y": None, "note": f"{label}: hyperpolarizing step, no transient: the only early "
                                                   "excursion is the capacitative surge"})
            continue
        y, r, c, base, spread, other = f.current(i, j, which)
        # interval: half a line width at the trace and at the baseline, twice the late trace's
        # SD, and the relative error of the scale bar; for the early current, widened to the
        # reading that skips the first 4% of the step instead of 1.5% (the surge's tail)
        dpx = f.lw / 2 + spread + 2.0
        dy = dpx * f.s_ma + abs(y) * f.rel_ma
        lo, hi = y - dy, y + dy
        extra = ""
        if other is not None:
            lo, hi = min(y, other) - dy, max(y, other) + dy
            extra = f"; skipping 4% of the step instead reads {other:.2f}"
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [c, r],
                    "px_lo": r - (hi - y) / f.s_ma, "px_hi": r + (y - lo) / f.s_ma,
                    "note": f"{label}: {which} current {-(r - base):.1f} px from the pre-step baseline "
                            f"(row {base:.0f}); 10 ma/cm^2 bar {f.bars[1][0]} px; line width {f.lw:.1f} px{extra}"})
    return out


def read_ap(image, at, j, label):
    f = Fig1(image)
    y, r, c, base = f.ap(j)
    dpx = f.lw / 2 + 2.0
    dy = dpx * f.s_mv + abs(y) * f.rel_mv
    return [{"x": float(xv), "y": y, "lo": y - dy, "hi": y + dy, "px": [c, r],
             "px_lo": r - dy / f.s_mv, "px_hi": r + dy / f.s_mv,
             "note": f"{label}: peak {base - r:.1f} px above the pre-stimulus baseline (row {base:.0f}); "
                     f"100 mv bar {f.bars[0][0]} px; line width {f.lw:.1f} px"} for xv in at]
