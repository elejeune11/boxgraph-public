"""Fig. 3a (p. 5): currents at +70 mv after initial depolarizations to -21 mv of various
durations, from a holding potential of -52 mv (axon 57-36, 20 degC). The large trace dipping
below zero is the current during the initial depolarization; each test current leaves it
where its initial step ended and rises toward about 8 ma/cm^2. The durations are not printed;
the test currents are counted from the left, which is the order of their durations.

Calibration, all from the image:
- current ticks are the short dashes printed left of the plot (labels 8 and 4); they are evenly
  spaced, so each takes the value 8 - 2 n from its distance to the top (8) dash in steps of the
  median spacing (the zero dash is joined to the start mark and is not used);
- time ticks are short vertical marks standing in one row under the traces; the rightmost is
  labelled 2.0 msec and the second from the left 1.0 msec, so from the right they are 2.0, 1.5,
  1.0, 0.5 msec. Their tops lean by a slope s, taken as the page's tilt: columns are corrected by
  c + s (r - r_ticks) and rows by r - s (c - c_dash). The misfit of each scale is in every
  interval, with a quarter of the tilt correction.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_grid", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_grid.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)


class Cal:
    def __init__(self, image):
        m = G.dark_mask(image)
        self.mask = m
        H, W = m.shape
        lab, n = ndi.label(m)
        dashes, vt = [], []
        for i, sl in enumerate(ndi.find_objects(lab), 1):
            h = sl[0].stop - sl[0].start
            w = sl[1].stop - sl[1].start
            ys, xs = np.nonzero(lab[sl] == i)
            c, r = float(xs.mean() + sl[1].start), float(ys.mean() + sl[0].start)
            if 35 <= w <= 90 and h <= 20 and sl[1].stop < 0.1 * W:
                dashes.append((c, r))
            if 45 <= h <= 70 and w <= 20:
                vt.append((c, float(sl[0].start)))
        dashes.sort(key=lambda d: d[1])
        # time ticks: the largest set of vertical marks whose tops lie within 12 px of a line
        best = []
        for c0, t0 in vt:
            grp = [(c, t) for c, t in vt if abs(t - t0) < 12]
            if len(grp) > len(best):
                best = grp
        best.sort()
        assert len(best) >= 3, vt
        self.ticks = best
        s = float(np.polyfit([c for c, _ in best], [t for _, t in best], 1)[0]) if len(best) > 1 else 0.0
        self.s = s
        self.rt = float(np.mean([t for _, t in best])) + 25
        vals = [2.0 - 0.5 * j for j in range(len(best))][::-1]
        self.ta, self.tb, self.mist = G.fit([c for c, _ in best], vals)
        top = dashes[0]
        diffs = np.diff([r for _, r in dashes])
        step = float(np.median(diffs[diffs < 1.5 * np.min(diffs)]))
        marks = []
        for c, r in dashes:
            v = 8.0 - 2.0 * round((r - top[1]) / step)
            marks.append((r - s * (c - top[0]), v))
        self.cdash = top[0]
        self.ia, self.ib, self.misi = G.fit([q[0] for q in marks], [q[1] for q in marks])
        self.imarks = marks

    def t(self, c, r):
        return self.ta + self.tb * (c + self.s * (r - self.rt))

    def i(self, c, r):
        return self.ia + self.ib * (r - self.s * (c - self.cdash))

    def row_of(self, i, c):
        return (i - self.ia) / self.ib + self.s * (c - self.cdash)


class CalB:
    """Fig. 3b, in its own crop. Current: the five dashes left of the panel (labels 8 and 4 printed;
    the dashes are evenly spaced with the zero dash missing where the time axis starts), each
    taking 8 - 2 n from its distance to the top dash in steps of the median single spacing. Time:
    the time axis is the long horizontal rule (row = p + s c); its ticks hang 10..40 px under it
    with nothing 15 px to either side; the rightmost is 1.5 msec, as the label 1.0 msec stands
    under the one before it (0.5 msec apart). Rows and columns are corrected for the tilt s."""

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
            if 40 <= w <= 100 and h <= 30 and sl[1].stop < 0.15 * W and sl[1].start > 20:
                ys, xs = np.nonzero(lab[sl] == i)
                dashes.append((float(xs.mean() + sl[1].start), float(ys.mean() + sl[0].start)))
        dashes.sort(key=lambda d: d[1])
        top = dashes[0]
        diffs = np.diff([r for _, r in dashes])
        step = float(np.median(diffs[diffs < 1.5 * np.min(diffs)]))
        marks = [(r - s * (c - top[0]), 8.0 - 2.0 * round((r - top[1]) / step)) for c, r in dashes]
        self.cdash = top[0]
        self.ia, self.ib, self.misi = G.fit([q[0] for q in marks], [q[1] for q in marks])
        self.imarks = marks
        cs = []
        for c in range(20, W - 20):
            r = int(self.rx(c))
            if m[r + 10:r + 40, c].all() and not m[r + 10:r + 40, c - 15].any() and not m[r + 10:r + 40, c + 15].any():
                cs.append(c)
        tt = []
        for c in cs:
            if tt and c - tt[-1][-1] <= 3:
                tt[-1].append(c)
            else:
                tt.append([c])
        tt = [float(np.mean(g)) for g in tt]
        tt = tt[-3:]
        assert len(tt) == 3, tt
        self.tt = tt
        self.ta, self.tb, self.mist = G.fit(tt, [0.5, 1.0, 1.5])
        self.ra = self.rx(tt[0])

    def t(self, c, r):
        return self.ta + self.tb * (c + self.ax[1] * (r - self.ra))

    def col_of(self, t, r):
        return (t - self.ta) / self.tb - self.ax[1] * (r - self.ra)

    def i(self, c, r):
        return self.ia + self.ib * (r - self.ax[1] * (c - self.cdash))


def _circles(cal):
    hole = ndi.binary_fill_holes(cal.mask) & ~cal.mask
    lab, n = ndi.label(hole)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        ys, xs = np.nonzero(lab[sl] == i)
        w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
        a = len(xs)
        if 300 <= a <= 3000 and min(w, h) >= 20 and max(w, h) < 1.4 * min(w, h) and a >= 0.65 * w * h:
            c, r = float(xs.mean() + sl[1].start), float(ys.mean() + sl[0].start)
            if c > cal.cdash + 150:
                out.append((c, r))
    return out


def circles_b(image, at):
    """Fig. 3b's circles (Eq. 6, t0 = 0.29 msec, tau = 0.2 msec): holes of a circle's size, right of
    the current dashes (the digit 0 of the labels has a smaller, taller hole)."""
    cal = CalB(image)
    out = []
    for c, r in _circles(cal):
        t, i_ = cal.t(c, r), cal.i(c, r)
        d = abs(cal.ib) * 3 + cal.misi
        out.append({"x": float(t), "y": float(i_), "lo": float(i_ - d), "hi": float(i_ + d), "px": [c, r],
                    "note": "circle (Eq. 6), centre of its hole; interval: 3 px and the current misfit"})
    out.sort(key=lambda d: d["x"])
    return out


def bundle_b(image, at):
    """Fig. 3b's superposed records: the middle of their band at each time, circles erased
    (35 px around each centre); read only where the column holds one band (runs under 25 px
    apart joined), above the time axis."""
    cal = CalB(image)
    m = cal.mask.copy()
    H, W = m.shape
    rr, cc = np.mgrid[0:H, 0:W]
    for c, r in _circles(cal):
        m &= (rr - r) ** 2 + (cc - c) ** 2 > 35 ** 2

    def band(col):
        g = []
        for a, b in G.runs(m[: int(cal.rx(col)) - 30, col]):
            if b - a < 5:
                continue
            if g and a - g[-1][1] < 25:
                g[-1] = (g[-1][0], b)
            else:
                g.append((a, b))
        return g

    out = []
    for tv in at:
        tv = float(tv)
        c = int(round(cal.col_of(tv, cal.ra - 600)))
        g = band(c)
        if len(g) != 1:
            out.append({"x": tv, "y": None, "note": f"{len(g)} dark runs in this column, not one band"})
            continue
        a, b = g[0]
        c = int(round(cal.col_of(tv, (a + b) / 2)))
        g = band(c)
        if len(g) != 1:
            out.append({"x": tv, "y": None, "note": "band splits at the refined column"})
            continue
        a, b = g[0]
        r = (a + b) / 2
        i_ = cal.i(c, r)
        d = abs(cal.ib) * ((b - a) / 2 + 1) + cal.misi
        out.append({"x": tv, "y": float(i_), "lo": float(i_ - d), "hi": float(i_ + d), "px": [float(c), r],
                    "px_lo": float(a), "px_hi": float(b),
                    "note": "middle of the band of superposed records; interval: half the band, 1 px and the current misfit"})
    return out


def crossings(cal, r, c_lo, c_hi):
    return [(a + c_lo, b + c_lo) for a, b in G.runs(cal.mask[int(round(r)), c_lo:c_hi]) if b - a < 60]


def trace_times(image, at, k, n):
    """The k-th test current from the left: the time at which it crosses each level in `at`.
    Read only where exactly n crossings are found right of the current dashes."""
    cal = Cal(image)
    c_lo = int(cal.cdash) + 150
    c_hi = image.shape[1] - 5
    out = []
    for iv in at:
        iv = float(iv)
        r = cal.row_of(iv, (c_lo + c_hi) / 2)
        runs = crossings(cal, r, c_lo, c_hi)
        if len(runs) != n:
            out.append({"x": iv, "y": None, "note": f"test current {k + 1}: {len(runs)} crossings at this level, not {n}"})
            continue
        a, b = runs[k]
        c = (a + b) / 2
        r = cal.row_of(iv, c)
        runs = crossings(cal, r, c_lo, c_hi)
        if len(runs) != n:
            out.append({"x": iv, "y": None, "note": f"test current {k + 1}: crossings change at the refined row"})
            continue
        a, b = runs[k]
        c = (a + b) / 2
        t = cal.t(c, r)
        d = abs(cal.tb) * ((b - a) / 2 + 1) + cal.mist + 0.25 * abs(cal.tb * cal.s * (r - cal.rt))
        out.append({"x": iv, "y": float(t), "lo": float(t - d), "hi": float(t + d), "px": [float(c), float(r)],
                    "note": f"test current {k + 1} from the left; interval: half the crossing, 1 px, the time misfit and a quarter of the tilt correction"})
    return out
