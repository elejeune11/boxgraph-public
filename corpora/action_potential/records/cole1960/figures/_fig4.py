"""Fig. 4a (p. 6): currents near the sodium potential (+46 mv, axon 57-77, 5 degC) after initial
depolarizations between -74 and +76 mv in 10 mv steps (E_H = -74 mv). Left of about 2.1 msec are
the currents during the initial steps; right of it the sixteen currents after the step to the
test potential fan out from their starting levels and converge. Only that right part is read:
at each time the traces are counted from the top.

Calibration, all from the image:
- current zero is the time axis, the longest horizontal rule (row = p + s * column);
- current ticks are the short dashes left of the plot. The lowest is labelled -4; the step
  between ticks is half the distance from it to the axis, and the other dashes take the value
  their distance from the axis gives (0 +/- whole steps of 2 ma/cm^2: 2, 4 (labelled), 6).
  Rows are corrected for the tilt s before they are calibrated;
- time ticks: short marks hanging 8..30 px under the axis with nothing 15 px to either side
  and nothing 30..45 px above the axis (the ticks rise at most 20 px above it; panel b's
  capacity transients, which reach the axis, run on above it).
  Only the two under the test traces are clear of the crossing traces of the left part; they
  are the 2 and 3 msec ticks (label 3 printed; the label 2 stands under the left one). With two
  ticks there is no misfit; 1.5 % of the time from the 2 msec tick is added to the interval
  (the ticks under the left part, where they can be seen, are spaced about that much closer).
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_grid", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_grid.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return [float(np.mean(g)) for g in out]


class Cal:
    def __init__(self, image):
        m = G.dark_mask(image)
        self.mask = m
        H, W = m.shape
        # the time axis: the highest of the long rules (panel b's axis lies lower, to the right)
        ls = [t for t in G.lines(m, "h", min_count=1000)]
        ax = sorted(ls, key=lambda t: t[0])[0]
        self.ax = ax
        self.rx = lambda c: ax[0] + ax[1] * c  # noqa: E731
        # current dashes: components 35..90 px wide and under 20 px tall in the left 8 %
        lab, n = ndi.label(m)
        dashes = []
        for i, sl in enumerate(ndi.find_objects(lab), 1):
            h = sl[0].stop - sl[0].start
            w = sl[1].stop - sl[1].start
            if 35 <= w <= 90 and h <= 20 and sl[1].start > 100 and sl[1].stop < 0.08 * W:
                ys, xs = np.nonzero(lab[sl] == i)
                dashes.append((float(xs.mean() + sl[1].start), float(ys.mean() + sl[0].start)))
        dashes.sort(key=lambda d: d[1])
        low = dashes[-1]
        r0 = self.rx(low[0])
        step = (low[1] - r0) / 2  # px per 2 ma/cm^2 (rows grow downward)
        marks = [(low[1], -4.0), (r0, 0.0)]
        for c, r in dashes[:-1]:
            v = -2.0 * round((r - self.rx(c)) / step)
            if v != 0:
                marks.append((r - ax[1] * (c - low[0]), v))
        self.cdash = low[0]
        self.ia, self.ib, self.misi = G.fit([q[0] for q in marks], [q[1] for q in marks])
        self.imarks = marks
        # time ticks under the axis, isolated
        cs = []
        for c in range(20, W - 20):
            r = int(self.rx(c))
            if (m[r + 8:r + 30, c].all() and not m[r + 8:r + 30, c - 15].any() and not m[r + 8:r + 30, c + 15].any()
                    and not m[r - 45:r - 30, c].any()):
                cs.append(c)
        tt = _groups(cs, gap=3)
        # the two ticks under the test traces: the last pair spaced like 1 msec of the plot
        # (more than a tenth of the width) along the axis
        tt = [t for t in tt if t < 0.6 * W]
        assert len(tt) >= 2, tt
        self.tt = tt[-2:]
        self.tb = 1.0 / (self.tt[1] - self.tt[0])
        self.ta = 2.0 - self.tb * self.tt[0]
        self.ra = self.rx(self.tt[0])

    def t(self, c, r):
        return self.ta + self.tb * (c + self.ax[1] * (r - self.ra))

    def col_of(self, t, r):
        return (t - self.ta) / self.tb - self.ax[1] * (r - self.ra)

    def i(self, c, r):
        return self.ia + self.ib * (r - self.ax[1] * (c - self.cdash))


class CalB:
    """Fig. 4b, in its own crop. Current zero is the time axis (the longest rule, row = p + s c);
    the current ticks are the dashes in the left tenth of the crop, the higher labelled 4: each
    takes 2 n from its height above the axis in steps of half the top dash's height. Time ticks
    hang 10..40 px under the axis with nothing 15 px to either side; they are labelled 0 to 4
    msec, so from the right they are 4, 3, 2, 1, 0. Rows and columns are corrected for the tilt."""

    def __init__(self, image):
        m = G.dark_mask(image)
        self.mask = m
        H, W = m.shape
        ax = sorted(G.lines(m, "h", min_count=800), key=lambda t: -t[2])[0]
        self.ax = ax
        self.rx = lambda c: ax[0] + ax[1] * c  # noqa: E731
        s = ax[1]
        lab, n = ndi.label(m)
        dashes = []
        for i, sl in enumerate(ndi.find_objects(lab), 1):
            h = sl[0].stop - sl[0].start
            w = sl[1].stop - sl[1].start
            if 40 <= w <= 100 and h <= 30 and sl[1].stop < 0.1 * W and sl[0].stop < self.rx(sl[1].start):
                ys, xs = np.nonzero(lab[sl] == i)
                dashes.append((float(xs.mean() + sl[1].start), float(ys.mean() + sl[0].start)))
        dashes.sort(key=lambda d: d[1])
        top = dashes[0]
        step = (self.rx(top[0]) - top[1]) / 2
        marks = [(self.rx(top[0]), 0.0)]
        for c, r in dashes:
            marks.append((r - s * (c - top[0]), 2.0 * round((self.rx(c) - r) / step)))
        self.cdash = top[0]
        self.ia, self.ib, self.misi = G.fit([q[0] for q in marks], [q[1] for q in marks])
        self.imarks = marks
        cs = []
        for c in range(20, W - 20):
            r = int(self.rx(c))
            if m[r + 10:r + 40, c].all() and not m[r + 10:r + 40, c - 15].any() and not m[r + 10:r + 40, c + 15].any():
                cs.append(c)
        tt = _groups(cs, gap=3)
        assert len(tt) >= 3, tt
        vals = [4.0 - j for j in range(len(tt))][::-1]
        self.tt = tt
        self.ta, self.tb, self.mist = G.fit(tt, vals)
        self.ra = self.rx(tt[0])

    def t(self, c, r):
        return self.ta + self.tb * (c + self.ax[1] * (r - self.ra))

    def i(self, c, r):
        return self.ia + self.ib * (r - self.ax[1] * (c - self.cdash))


def circles_b(image, at):
    """Fig. 4b's circles (Eq. 6, t0 = 1.3 msec, tau = 0.9 msec): holes of a circle's size above the
    time axis and right of the current dashes."""
    cal = CalB(image)
    hole = ndi.binary_fill_holes(cal.mask) & ~cal.mask
    lab, n = ndi.label(hole)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        ys, xs = np.nonzero(lab[sl] == i)
        w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
        a = len(xs)
        if not (300 <= a <= 3000 and min(w, h) >= 20 and max(w, h) < 1.4 * min(w, h) and a >= 0.65 * w * h):
            continue
        c, r = float(xs.mean() + sl[1].start), float(ys.mean() + sl[0].start)
        if c < cal.cdash + 150 or r > cal.rx(c) - 15:
            continue
        t, i_ = cal.t(c, r), cal.i(c, r)
        d = abs(cal.ib) * 3 + cal.misi
        out.append({"x": float(t), "y": float(i_), "lo": float(i_ - d), "hi": float(i_ + d), "px": [c, r],
                    "note": "circle (Eq. 6), centre of its hole; interval: 3 px and the current misfit"})
    out.sort(key=lambda d: d["x"])
    return out


def runs_at(cal, c, ilo=0.15, ihi=7.5):
    top = int(cal.ia and (ihi - cal.ia) / cal.ib)
    bot = int((ilo - cal.ia) / cal.ib)
    c = int(round(c))
    out = []
    for a, b in G.runs(cal.mask[max(0, top):bot, c]):
        out.append((a + max(0, top), b + max(0, top)))
    return out


def trace(image, at, k, n=16):
    """The k-th test trace from the top (k = 0..15): current at each time (msec) in `at`.
    A time is read only where exactly sixteen crossings are found in its column."""
    cal = Cal(image)
    out = []
    for tv in at:
        tv = float(tv)
        c = cal.col_of(tv, cal.ra - 600)
        rs = runs_at(cal, c)
        if len(rs) != n:
            out.append({"x": tv, "y": None, "note": f"trace {k + 1} from the top: {len(rs)} crossings in this column, not {n}"})
            continue
        a, b = rs[k]
        r = (a + b) / 2
        c = cal.col_of(tv, r)
        rs = runs_at(cal, c)
        if len(rs) != n:
            out.append({"x": tv, "y": None, "note": f"trace {k + 1} from the top: crossings change at the refined column"})
            continue
        a, b = rs[k]
        r = (a + b) / 2
        i_ = cal.i(c, r)
        d = abs(cal.ib) * ((b - a) / 2 + 1) + cal.misi + abs(cal.ib) * 0.25 * abs(cal.ax[1] * (c - cal.cdash))
        out.append({"x": tv, "y": float(i_), "lo": float(i_ - d), "hi": float(i_ + d), "px": [float(c), float(r)],
                    "px_lo": float(a), "px_hi": float(b),
                    "note": f"trace {k + 1} from the top; interval: half the crossing, 1 px, the current misfit and a quarter of the tilt correction"})
    return out
