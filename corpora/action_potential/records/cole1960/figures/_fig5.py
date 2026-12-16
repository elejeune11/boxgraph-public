"""Fig. 5a (p. 7): membrane current at the test potential after 3 msec prepulses to -52, -72,
-93, -113, -133, -162 and -212 mv (axon 57-36, 20 degC), as labelled in the figure; the traces
rise later the larger the prepulse, so left to right in the rising phase they are -52 ... -212.

Calibration, all from the image:
- the time axis is the long horizontal rule at the bottom (row = p + s * column; the scan is
  tilted by s); the time ticks are the three short marks hanging under it, labelled 0, 0.5
  and 1.0 msec. Columns are corrected for the tilt as a rotation, c + s (r - r_axis), before
  they are calibrated (the vertical rules of a rotated page lean by -s);
- the current ticks are the two dashes printed left of the capacity transient, labelled 10 and
  5 (ma/cm^2). Rows are corrected for the tilt, r - s (c - c_dash). The current zero is not
  drawn; it follows from the two ticks (the time axis lies about 0.1 ma/cm^2 below it).
Every interval holds the calibration misfit (the three time ticks are not quite evenly spaced)
and a quarter of the tilt correction.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_grid", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_grid.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)

LABELS = ["-52", "-72", "-93", "-113", "-133", "-162", "-212"]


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
        ax = sorted(G.lines(m, "h", min_count=500), key=lambda t: -t[2])[0]
        self.ax = ax
        self.rx = lambda c: ax[0] + ax[1] * c  # noqa: E731
        s = ax[1]
        # time ticks: narrow marks 6..20 px under the axis
        cols = [c for c in range(W) if m[int(self.rx(c)) + 6:int(self.rx(c)) + 20, c].all()]
        tt = _groups(cols, gap=3)
        assert len(tt) >= 3, tt
        tt = tt[:3]
        self.tticks = tt
        self.ra = self.rx(tt[0])
        self.ta, self.tb, self.mist = G.fit(tt, [0.0, 0.5, 1.0])
        # the capacity transient: the column band with most dark pixels in the left quarter
        colsum = m[: int(self.ra) - 50, : W // 4].sum(axis=0)
        self.cband = int(np.argmax(colsum))
        # current ticks: horizontal dashes 35..70 px long ending within 40 px left of the band
        rows = []
        for r in range(0, int(self.ra) - 50):
            left = self.cband - 60
            for a, b in G.runs(m[r, : self.cband]):
                if 35 <= b - a <= 70 and left - 20 <= b <= self.cband:
                    rows.append(r)
        yt = _groups(rows, gap=2)
        assert len(yt) == 2, yt
        self.cdash = self.cband - 40
        self.ia, self.ib, self.misi = G.fit(yt, [10.0, 5.0])
        self.misi = max(self.misi, 0.02)

    def t(self, c, r):
        return self.ta + self.tb * (c + self.ax[1] * (r - self.ra))

    def i(self, c, r):
        return self.ia + self.ib * (r - self.ax[1] * (c - self.cdash))

    def row_of(self, i, c):
        return (i - self.ia) / self.ib + self.ax[1] * (c - self.cdash)

    def dt(self, c, r, half_px):
        tilt = abs(self.ax[1] * (r - self.ra)) * abs(self.tb)
        return abs(self.tb) * (half_px + 1) + self.mist + 0.25 * tilt


def crossings(cal, r, c_lo, c_hi):
    out = []
    for a, b in G.runs(cal.mask[int(round(r)), c_lo:c_hi]):
        if b - a < 60:
            out.append((a + c_lo, b + c_lo))
    return out


def trace_times(image, at, k):
    """Trace k (0..6 = -52 ... -212 mv): the time (msec) at which it crosses each current level
    in `at` (ma/cm^2). Crossings are counted from 0.15 msec on (clear of the capacity
    transient); a level is read only where the seven leftmost crossings are clear of each
    other (seven runs, each under 60 px wide)."""
    cal = Cal(image)
    c_lo = int(round((0.15 - cal.ta) / cal.tb))
    c_hi = image.shape[1] - 5
    out = []
    for iv in at:
        iv = float(iv)
        r = cal.row_of(iv, (c_lo + c_hi) / 2)
        runs = crossings(cal, r, c_lo, c_hi)
        if len(runs) < 7:
            out.append({"x": iv, "y": None, "note": f"trace {LABELS[k]} mv: {len(runs)} crossings at this level, fewer than seven"})
            continue
        a, b = runs[k]
        c = (a + b) / 2
        r = cal.row_of(iv, c)
        runs = crossings(cal, r, c_lo, c_hi)
        if len(runs) < 7:
            out.append({"x": iv, "y": None, "note": f"trace {LABELS[k]} mv: crossings change at the refined row"})
            continue
        a, b = runs[k]
        c = (a + b) / 2
        t = cal.t(c, r)
        d = cal.dt(c, r, (b - a) / 2)
        out.append({"x": iv, "y": float(t), "lo": float(t - d), "hi": float(t + d), "px": [float(c), float(r)],
                    "note": f"trace {LABELS[k]} mv: centre of the crossing; interval: half the run, 1 px, the time misfit and a quarter of the tilt correction"})
    return out


class CalB(Cal):
    """Panel b in a crop holding both panels: current from panel a's two dashes (panel b has
    no current scale; the caption and the shared baseline put both on one scale), with an
    allowance for the tilt across the gap (the time axis of panel a alone leans by about
    0.005, the two axes together by 0.001); time from panel b's own ticks labelled 0.5 and
    1.0 msec, the two rightmost marks under the axes (its 0 mark stands among the marks for
    the ends of the prepulses and is not used). The two-tick time scale borrows panel a's
    tick misfit."""

    def __init__(self, image):
        super().__init__(image)
        m = self.mask
        W = m.shape[1]
        cols = [c for c in range(W) if m[int(self.rx(c)) + 6:int(self.rx(c)) + 20, c].all()]
        tt = _groups(cols, gap=3)
        b5, b10 = tt[-2], tt[-1]
        sp = (self.tticks[2] - self.tticks[0]) / 2
        assert abs((b10 - b5) - sp) < 0.1 * sp, (tt, sp)
        self.btt = [b5, b10]
        self.tbb = 0.5 / (b10 - b5)
        self.tab = 0.5 - self.tbb * b5

    def tb_(self, c, r):
        return self.tab + self.tbb * (c + self.ax[1] * (r - self.ra))

    def col_b(self, t, r):
        return (t - self.tab) / self.tbb - self.ax[1] * (r - self.ra)

    def di(self, c, half_px):
        tilt = 0.005 * abs(c - self.cdash)
        return abs(self.ib) * (half_px + 1 + tilt) + self.misi


def circles_b(image, at):
    """Panel b's circles (Eq. 5): light holes of a circle's size right of panel a's last tick."""
    from scipy import ndimage as ndi
    cal = CalB(image)
    m = cal.mask
    hole = ndi.binary_fill_holes(m) & ~m
    lab, n = ndi.label(hole)
    out = []
    xmin = cal.tticks[2] + 300
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        ys, xs = np.nonzero(lab[sl] == i)
        w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
        a = len(xs)
        if not (300 <= a <= 3000 and min(w, h) >= 20 and max(w, h) < 1.4 * min(w, h) and a >= 0.65 * w * h):
            continue
        c = float(xs.mean() + sl[1].start)
        r = float(ys.mean() + sl[0].start)
        if c < xmin or r > cal.ra - 20:
            continue
        t = cal.tb_(c, r)
        i_ = cal.i(c, r)
        d = cal.di(c, 2)
        out.append({"x": float(t), "y": float(i_), "lo": float(i_ - d), "hi": float(i_ + d), "px": [c, r],
                    "note": "circle (Eq. 5), centre of its hole; interval: 2 px, 1 px, the tilt allowance and the current misfit"})
    out.sort(key=lambda d: d["x"])
    return out


def bundle_b(image, at):
    """Panel b's superposed traces: at each time in `at`, the middle of the dark band the seven
    shifted traces make, with the circles erased (pixels within 35 px of a circle's centre);
    the interval is half the band. Read only where the column holds one band."""
    cal = CalB(image)
    m = cal.mask.copy()
    H, W = m.shape
    rr, cc = np.mgrid[0:H, 0:W]
    for d in circles_b(image, []):
        c, r = d["px"]
        m &= (rr - r) ** 2 + (cc - c) ** 2 > 35 ** 2
    def band(col):
        # the traces are not all exactly superposed: runs less than 25 px apart are one band
        g = []
        for a, b in G.runs(m[: int(cal.ra) - 30, col]):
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
        r0 = cal.row_of(5.0, cal.btt[0])
        c = int(round(cal.col_b(tv, r0)))
        g = band(c)
        if len(g) != 1:
            out.append({"x": tv, "y": None, "note": f"{len(g)} dark runs in this column, not one band"})
            continue
        a, b = g[0]
        r = (a + b) / 2
        c = int(round(cal.col_b(tv, r)))
        g = band(c)
        if len(g) != 1:
            out.append({"x": tv, "y": None, "note": "band splits at the refined column"})
            continue
        a, b = g[0]
        r = (a + b) / 2
        i_ = cal.i(c, r)
        d = cal.di(c, (b - a) / 2)
        out.append({"x": tv, "y": float(i_), "lo": float(i_ - d), "hi": float(i_ + d), "px": [float(c), float(r)],
                    "px_lo": float(a), "px_hi": float(b),
                    "note": "middle of the band of superposed traces; interval: half the band, 1 px, the tilt allowance and the current misfit"})
    return out


def half_max_time(image, at, k=6):
    """The last trace (-212 mv): the time at which it reaches half its largest current. At the
    right end of the records the traces are stacked with -212 lowest (it rises last), so its
    largest current is read at the bottom edge of the bundle of traces over the last 40 px
    before the records end, moved up by half the line width; it is measured from the zero the
    two current ticks imply. The trace is then crossed at half that current as in trace_times.
    Returned at x = 0.5 (the fraction of the maximum)."""
    cal = Cal(image)
    m = cal.mask
    rtop = int(cal.row_of(7.0, m.shape[1] / 2))
    band = m[:rtop]
    cols = np.nonzero(band.any(axis=0))[0]
    cols = cols[cols > int(round((0.8 - cal.ta) / cal.tb))]
    end = int(cols.max())
    bottoms, widths = [], []
    for c in range(end - 60, end - 20):
        rr = np.nonzero(band[:, c])[0]
        if len(rr):
            g = G.runs(band[:, c])
            a, b = g[-1]
            bottoms.append(b)
            widths.append(b - a + 1)
    lw = float(np.median([w for w in widths if w < 25])) if any(w < 25 for w in widths) else 10.0
    r = float(np.median(bottoms)) - lw / 2
    c = float(end - 40)
    best = (c, r)
    imax = cal.i(*best)
    half = imax / 2
    res = trace_times(image, [half], k)[0]
    res["x"] = 0.5
    if res.get("y") is not None:
        res["note"] = (f"trace {LABELS[k]} mv: largest current {imax:.2f} ma/cm^2 (top of its plateau, "
                       f"at {cal.t(*best):.2f} msec); time at half of it, {half:.2f} ma/cm^2. " + res["note"])
    return [res]
