"""Fig. 2, the two thalamo-cortical (TC) panels (p. 2), read from one crop holding both.

Calibration, all from the image:
- voltage: the vertical scale bar labelled "20 mV" (in the right TC panel) gives mV per pixel; the
  level of each panel is fixed by the flat baseline of v that the panel labels ("-63 mV" on the left,
  "-87 mV" on the right). The bar's drawn length includes an unknown line cap, so the 20 mV length
  is taken as anywhere between the dark run and the dark run less one bar width.
- time: the horizontal bar labelled "40 ms" gives ms per pixel (same treatment of its caps); the
  origin of time in each panel is the vertical edge of the current step drawn under the trace.
The bars are drawn only in the right TC panel; the left panel is read with the same bars (an
assumption: the two panels sit side by side in one row and are drawn alike).
"""
import numpy as np


class TC:
    def __init__(self, image):
        g = np.asarray(image, dtype=float)
        if g.ndim == 3:
            g = g[..., :3].mean(axis=2)
        self.dark = g < 128
        self.H, self.W = self.dark.shape
        self._bars()
        self.split = int(0.47 * self.W)  # between the two panels (blank band)
        self.lw = self._line_width()

    # ---- scale bars: the longest straight runs in the top right corner ----
    @staticmethod
    def _runs(v):
        idx = np.nonzero(v)[0]
        if len(idx) == 0:
            return []
        out, s = [], idx[0]
        for a, b in zip(idx[:-1], idx[1:]):
            if b != a + 1:
                out.append((s, a))
                s = b
        out.append((s, idx[-1]))
        return out

    def _bars(self):
        r0, r1, c0 = 0, int(0.55 * self.H), int(0.84 * self.W)
        best = (0, None)
        for c in range(c0, self.W):
            for s, e in self._runs(self.dark[r0:r1, c]):
                if e - s > best[0]:
                    best = (e - s, (c, s, e))
        # the bar's columns: those whose run is near the longest
        cols = [c for c in range(c0, self.W)
                if any(e - s > 0.9 * best[0] for s, e in self._runs(self.dark[r0:r1, c]))]
        _, (c, s, e) = best
        self.vbar_len = e - s + 1
        self.vbar_w = max(cols) - min(cols) + 1
        best = (0, None)
        for r in range(r0, r1):
            for s, e in self._runs(self.dark[r, c0:]):
                if e - s > best[0]:
                    best = (e - s, (r, s + c0, e + c0))
        rows = [r for r in range(r0, r1)
                if any(e - s > 0.9 * best[0] for s, e in self._runs(self.dark[r, c0:]))]
        _, (r, s, e) = best
        self.hbar_len = e - s + 1
        self.hbar_w = max(rows) - min(rows) + 1
        # px per unit: nominal (cap half a width) and its two extremes
        self.mv = {"mid": (self.vbar_len - self.vbar_w / 2) / 20.0,
                   "long": self.vbar_len / 20.0, "short": (self.vbar_len - self.vbar_w) / 20.0}
        self.ms = {"mid": (self.hbar_len - self.hbar_w / 2) / 40.0,
                   "long": self.hbar_len / 40.0, "short": (self.hbar_len - self.hbar_w) / 40.0}

    def _line_width(self):
        # thickness of the left baseline of v
        _, (s, e) = self.baseline("left", with_run=True)
        return e - s + 1

    # ---- panel geometry ----
    def cols(self, side):
        return (0, self.split) if side == "left" else (self.split, int(0.985 * self.W))

    def step_col(self, side):
        """The vertical edge of the current step: the column of the lower half with the longest
        vertical dark run (the step's riser)."""
        c0, c1 = self.cols(side)
        r0 = int((0.78 if side == "left" else 0.84) * self.H)  # below the right trace's baseline
        cands = []
        for c in range(c0, c1):
            L = max((e - s for s, e in self._runs(self.dark[r0:, c])), default=0)
            cands.append((L, c))
        Lmax = max(cands)[0]
        cs = [c for L, c in cands if L > 0.8 * Lmax]
        return 0.5 * (min(cs) + max(cs)), (max(cs) - min(cs) + 1)

    def baseline(self, side, with_run=False):
        """Row of the flat baseline of v before the step: the upper dark run, a few line widths
        left of the step, in the band between the label text and the current trace."""
        cstep, _ = self.step_col(side)
        c = int(cstep - 0.01 * self.W)
        runs = [(s, e) for s, e in self._runs(self.dark[int(0.45 * self.H):int(0.85 * self.H), c])]
        off = int(0.45 * self.H)
        runs = [(s + off, e + off) for s, e in runs if 4 <= e - s <= 30]
        s, e = runs[0]  # the uppermost: v's baseline (the current traces lie below the band)
        if with_run:
            return 0.5 * (s + e), (s, e)
        return 0.5 * (s + e)

    def spikes(self, side):
        """Apexes of the spikes: groups of columns where the trace reaches above the top fifth."""
        c0, c1 = self.cols(side)
        lim = int(0.25 * self.H)
        tops = []
        for c in range(c0, c1):
            top = int(0.045 * self.H)  # below the panel titles
            rows = np.nonzero(self.dark[top:lim, c])[0]
            if len(rows) and rows.min() > 0:  # a run cut by the band's top is a title letter
                tops.append((c, rows.min() + top))
        groups, cur = [], []
        for c, r in tops:
            if cur and c > cur[-1][0] + 2:
                groups.append(cur)
                cur = []
            cur.append((c, r))
        if cur:
            groups.append(cur)
        out = []
        for g in groups:
            rmin = min(r for _, r in g)
            if rmin > 0.1 * self.H:  # not a spike (the 20 mV bar starts lower)
                continue
            cs = [c for c, r in g if r <= rmin + 2]
            out.append((0.5 * (min(cs) + max(cs)), rmin, len(g)))
        return out

    # ---- conversions with intervals ----
    def volts(self, row, side, label_mv, row_err):
        b = self.baseline(side)
        vals = {k: label_mv + (b - row) / s for k, s in self.mv.items()}
        # row error: the read row and the baseline row each within half a line width
        e = row_err / self.mv["short"]
        lo = min(vals.values()) - e
        hi = max(vals.values()) + e
        return vals["mid"], lo, hi

    def times(self, col, side, col_err):
        c, w = self.step_col(side)
        vals = {k: (col - c) / s for k, s in self.ms.items()}
        e = (col_err + w / 2) / self.ms["short"]
        return vals["mid"], min(vals.values()) - e, max(vals.values()) + e

    def trace_row(self, col, side):
        """Centre row of v at a column, in the band above the current traces."""
        r0, r1 = int(0.5 * self.H), int(0.78 * self.H)  # below the scale bars' labels
        runs = [(s + r0, e + r0) for s, e in self._runs(self.dark[r0:r1, int(round(col))])]
        if not runs:
            return None
        s, e = runs[0]
        return 0.5 * (s + e)
