"""Fig. 5 B (PDF p. 12): the two straight lines (exponential fits) through the Scheme V forward
rates on a log10 rate axis. `read` returns the upper line (the faster rate, unfilled symbols);
fig5b_slow.py the lower one.

Calibration, from the image (ink darker than 128):
- x: the x axis is the lowest group of rows whose longest ink run is over 40% of the width;
  ticks point down from it (as in _common.py) and are matched to the labels 0, 20, ..., 80.
- y: the y axis is tilted by the scan (about 1 px in 90) and symbols at 0 mV sit on it, one
  group right at the 1000 tick, so its ticks are found row by row against a fitted axis line:
  the axis is the thin ink run nearest the axis column guessed from the column sums; its right
  edge is fitted by a straight line (rows whose run is wider than 3 line widths, i.e. a tick or
  a symbol joins it, are left out of the fit). In each row the ink joined to the axis on its
  left is a tick; groups of rows 3 line widths high at most are ticks (symbols are taller).
  The ticks of a log axis stand at 600, 700, 800, 900, 1000, 2000, ..., 9000, 10000; the top
  tick (the longest, labelled 10000) anchors them and the decade length is the one that makes
  the most ticks fall within 4 px of a predicted position; a straight line in log10 is then
  fitted through the matched ticks, and its largest misfit widens every interval.
- the lines: in each column inside the plot the ink runs are listed; with exactly two runs
  the upper is the fast line and the lower the slow one. Each line's value is the run's centre,
  its interval the run's half-length (at least half the 10 px line width) plus the misfit.
  The x positions asked lie half-way between the 5 mV columns of symbols.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [0, 20, 40, 60, 80]
Y_TICKS = [600, 700, 800, 900, 1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000]


class Cal5:
    def __init__(self, image):
        ink = F.ink_of(image)
        self.ink = ink
        H, W = ink.shape
        rowrun = np.array([F.longest(ink[r]) for r in range(H)])
        g = F._group(np.flatnonzero(rowrun > 0.4 * W))[-1]
        self.xa0, self.xa1 = g
        self.lw = self.xa1 - self.xa0
        # the y axis: column sums above the x axis, over the left third
        cs = ink[:self.xa0, :W // 3].sum(axis=0)
        cg = int(np.argmax(cs))
        rows, edges = [], []
        for r in range(0, self.xa0):
            best = None
            for a, b in F.runs(ink[r, cg - 60:cg + 61]):
                a, b = a + cg - 60, b + cg - 60
                if a - 8 <= cg <= b + 8 and (best is None or abs((a + b) / 2 - cg) < abs((best[0] + best[1]) / 2 - cg)):
                    best = (a, b)
            if best and best[1] - best[0] <= 3 * self.lw:
                rows.append(r)
                edges.append(best[1])
        rows, edges = np.array(rows, float), np.array(edges, float)
        keep = np.ones(len(rows), bool)
        for _ in range(3):
            p = np.polyfit(rows[keep], edges[keep], 1)
            res = edges - np.polyval(p, rows)
            keep = np.abs(res) <= max(3.0, 3 * np.median(np.abs(res[keep])))
        self.axis = p
        wid = []
        for r in rows[keep][::20].astype(int):
            e = int(round(np.polyval(p, r)))
            n = 0
            while ink[r, e - 1 - n]:
                n += 1
            wid.append(n)
        self.alw = int(np.median(wid))
        top = int(rows[keep].min())
        # ticks: ink joined to the axis on its left, row by row
        left = np.zeros(H, int)
        for r in range(top, self.xa1):
            e = int(round(np.polyval(p, r))) - self.alw - 1
            n = 0
            while e - n >= 0 and ink[r, e - n]:
                n += 1
            left[r] = n
        ticks = F._ticks(left, 6, self.lw)
        ticks.sort()
        anchor = ticks[0][0]  # the top tick: 10000
        lv = np.log10(Y_TICKS)
        best = None
        for D in np.arange(300, 2000, 0.5):  # decade length in px
            pred = anchor + (4 - lv) * D
            m = [min(abs(t - q) for t, _ in ticks) for q in pred]
            score = sum(d <= 4 for d in m)
            if best is None or score > best[0] or (score == best[0] and sum(m) < best[1]):
                best = (score, sum(m), D)
        D = best[2]
        pred = anchor + (4 - lv) * D
        pos, val = [], []
        for q, v in zip(pred, lv):
            t = min((t for t, _ in ticks), key=lambda t: abs(t - q))
            if abs(t - q) <= 4:
                pos.append(t)
                val.append(v)
        self.nticks = len(pos)
        if self.nticks < 6:
            raise RuntimeError(f"y: only {self.nticks} ticks matched a log axis")
        b, a = np.polyfit(pos, val, 1)
        self.ya, self.yb = a, b
        mis_y = float(np.max(np.abs((np.array(val) - (a + b * np.array(pos))) / b)))
        # x ticks
        down = np.zeros(W, int)
        for c in range(W):
            n = 0
            while self.xa1 + n < H and ink[self.xa1 + n, c]:
                n += 1
            down[c] = n
        xt = F._ticks(down, 6, self.lw)
        mx = max(n for _, n in xt)
        xpos = sorted(t for t, n in xt if n >= 0.7 * mx)
        self.xa, self.xb, mis_x = F._fit(xpos, X_LABELS, False, "x")
        self.mis = max(mis_x, mis_y, 0.5)

    def y(self, row):
        return float(10 ** (self.ya + self.yb * row))

    def col(self, x):
        return float((x - self.xa) / self.xb)

    def axis_col(self, row):
        return float(np.polyval(self.axis, row))


def read_line(image, at, which):
    cal = Cal5(image)
    out = []
    for x in at:
        c = int(round(cal.col(x)))
        v = cal.ink[:cal.xa0 - cal.lw - 2, c]
        rs = [(s, e) for s, e in F.runs(v) if e - s >= 3]
        if len(rs) != 2:
            out.append({"x": x, "y": None, "note": f"{len(rs)} ink runs in the column, not the two lines"})
            continue
        s, e = rs[0] if which == "upper" else rs[1]
        mid = (s + e - 1) / 2.0
        half = max((e - s) / 2.0, 5.0) + cal.mis
        y = cal.y(mid)
        out.append({"x": float(x), "y": y, "lo": cal.y(mid + half), "hi": cal.y(mid - half), "px": [float(c), mid],
                    "px_lo": mid - half, "px_hi": mid + half,
                    "note": f"{which} of 2 runs, rows {s}-{e - 1}; y axis from {cal.nticks} ticks, misfit {cal.mis:.1f} px"})
    return out


def read(image, at):
    return read_line(image, at, "upper")
