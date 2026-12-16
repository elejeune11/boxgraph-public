"""Shared reading code for the oscilloscope traces of armstrong1973 (Fig. 1d, 2 and 3).

The traces have no axes. Each panel is calibrated from its own marks, all found in the image:
  - current: the vertical calibration bar beside the trace (the longest vertical dark run in a
    search box); its length in pixels is the printed bar value (0.02, 0.05, 2.5 or 10 pA/um^2,
    the label printed beside it). Its two ends are uncertain by a few pixels (the scan is
    upsampled from a coarse raster, ~5 px per scan pixel at 1200 dpi), giving a relative error.
  - time: the horizontal 0.4 ms bar (the longest horizontal dark run in its box).
  - time zero: the left window arrow (the column of the longest vertical dark run in a box under
    the trace), i.e. the instant the window opened. x is the time after the window opened.
  - zero current: the thin straight line drawn across the panel ("the thin lines give the current
    level approached by the end of the trace", p. 2), fitted as a straight line through the thin
    dark runs in a strip, so a slight tilt of the print is followed; or, where no thin line is
    drawn (Fig. 1d), the level of the trace segment drawn before the window opened.
Up is outward current (positive), as in the paper (outward gating current is drawn upward).

Trace: at each x the column c = arrow + x * px_per_ms is searched for dark runs inside the
panel's band (excluded boxes for labels, bars and arrows removed; a run that is only the thin
line is dropped). Dotted stretches (one dot per 20 us averaging interval) may leave c in a gap,
so the search widens to the nearest column with a run within half a dot spacing. Readings go
forward in x: the first takes the run farthest from the zero line (the transient), each later
one the run nearest the previous reading, so the chain follows the dots and not a stretch of
trace lying on the line nearby. Mode 'top' / 'bottom' instead takes the highest / lowest run
(the two branches of the Fig. 1d test currents).

Interval (95%): half the trace's half-thickness plus 3 px for the trace centre, the zero line's
fit misfit, the local slope (from the neighbouring readings) times the column offset of the run
read from the wanted column plus 4 px (the arrow's and the time bar's placement), and the bars'
relative errors, all combined linearly.
"""
import numpy as np


def dark(image):
    g = image[..., :3].mean(axis=2) if image.ndim == 3 else image
    return g < 128


def runs(v):
    v = np.r_[False, np.asarray(v, bool), False].astype(int)
    d = np.diff(v)
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def vbar(m, box):
    """Longest vertical run in box (c0, r0, c1, r1): (length, column centre, top, bottom)."""
    c0, r0, c1, r1 = box
    best = []
    for c in range(c0, c1):
        for a, b in runs(m[r0:r1, c]):
            best.append((b - a, c, r0 + a, r0 + b))
    L = max(t[0] for t in best)
    stem = [t for t in best if t[0] >= 0.9 * L]
    col = float(np.mean([t[1] for t in stem]))
    top = float(np.median([t[2] for t in stem]))
    bot = float(np.median([t[3] for t in stem]))
    return bot - top, col, top, bot


def hbar(m, box):
    """Longest horizontal run in box: (length, row centre, left, right)."""
    c0, r0, c1, r1 = box
    best = []
    for r in range(r0, r1):
        for a, b in runs(m[r, c0:c1]):
            best.append((b - a, r, c0 + a, c0 + b))
    L = max(t[0] for t in best)
    bar = [t for t in best if t[0] >= 0.9 * L]
    left = float(np.median([t[2] for t in bar]))
    right = float(np.median([t[3] for t in bar]))
    return right - left, float(np.mean([t[1] for t in bar])), left, right


def thin_line(m, box, max_thick=12):
    """Straight-line fit through the thin dark runs in box: returns (f(col) -> row, thickness, misfit px)."""
    c0, r0, c1, r1 = box
    cols, rows, th = [], [], []
    for c in range(c0, c1, 3):
        rs = [(a, b) for a, b in runs(m[r0:r1, c]) if b - a <= max_thick]
        if len(rs) == 1:
            a, b = rs[0]
            cols.append(c)
            rows.append(r0 + (a + b - 1) / 2)
            th.append(b - a)
    cols, rows = np.array(cols, float), np.array(rows)
    keep = np.ones(len(cols), bool)
    for _ in range(3):
        p = np.polyfit(cols[keep], rows[keep], 1)
        res = rows - np.polyval(p, cols)
        s = max(1.0, 2.5 * np.median(np.abs(res[keep])))
        keep = np.abs(res) <= s
    p = np.polyfit(cols[keep], rows[keep], 1)
    misfit = float(np.sqrt(np.mean((rows[keep] - np.polyval(p, cols[keep])) ** 2)))
    return (lambda c: float(np.polyval(p, c))), float(np.median(np.array(th)[keep])), misfit


def segment_level(m, box):
    """Level of a short trace segment (the trace before the window opened): median row of run centres."""
    c0, r0, c1, r1 = box
    rows, th = [], []
    for c in range(c0, c1):
        rs = runs(m[r0:r1, c])
        if rs:
            a, b = max(rs, key=lambda t: t[1] - t[0])
            rows.append(r0 + (a + b - 1) / 2)
            th.append(b - a)
    rows = np.array(rows)
    r = float(np.median(rows))
    misfit = float(np.sqrt(np.mean((rows - r) ** 2)))
    return (lambda c: r), float(np.median(th)), misfit


class Panel:
    def __init__(self, image, spec):
        m = dark(image)
        self.m = m.copy()
        self.spec = spec
        L, _, _, _ = vbar(m, spec["ibar"])
        self.ibar_px = L
        self.px_per_unit = L / spec["ibar_value"]
        T, _, _, _ = hbar(m, spec["tbar"])
        self.tbar_px = T
        self.px_per_ms = T / spec["tbar_ms"]
        _, self.arrow, _, _ = vbar(m, spec["arrow"])
        if "line" in spec:
            self.base, self.line_th, self.line_misfit = thin_line(m, spec["line"])
        else:
            self.base, self.line_th, self.line_misfit = segment_level(m, spec["segment"])
            self.line_th = 0.0
        for (c0, r0, c1, r1) in spec.get("exclude", []):
            self.m[r0:r1, c0:c1] = False
        self.band = spec["band"]   # (r0, r1)
        self.rel = 2 * 3.0 / L + 2 * 3.0 / T   # bar ends and time-bar ends, +-3 px each

    def cands(self, c):
        """Candidate runs (top, bottom) in column c within the band, not the thin line alone."""
        r0, r1 = self.band
        c = int(round(c))
        if c < 0 or c >= self.m.shape[1]:
            return []
        out = []
        lr = self.base(c)
        for a, b in runs(self.m[r0:r1, c]):
            a, b = r0 + a, r0 + b
            if self.line_th and a >= lr - self.line_th / 2 - 3 and b <= lr + self.line_th / 2 + 4 \
                    and b - a <= self.line_th + 3:
                continue
            out.append((a, b))
        return out

    def near(self, c, half):
        """Runs in the column nearest c that has any, within +-half: (column, runs)."""
        for d in range(0, int(half) + 1):
            for cc in ((c - d, c + d) if d else (c,)):
                rs = self.cands(cc)
                if rs:
                    return cc, rs
        return None, []

    def _label(self):
        """Connected components of the band, the thin line removed, and each one's extent."""
        from scipy import ndimage as ndi
        r0, r1 = self.band
        sub = self.m[r0:r1].copy()
        if self.line_th:
            w = self.line_th / 2 + 1
            for c in range(sub.shape[1]):
                lr = self.base(c) - r0
                sub[max(0, int(lr - w)):max(0, int(lr + w + 1)), c] = False
        lab, n = ndi.label(sub, structure=np.ones((3, 3)))
        self.lab = lab
        self.comp = {}
        for k, sl in enumerate(ndi.find_objects(lab), start=1):
            if sl is None:
                continue
            rr, cc = np.nonzero(lab[sl] == k)
            self.comp[k] = dict(col=float(cc.mean() + sl[1].start), row=float(rr.mean() + sl[0].start + r0),
                                width=sl[1].stop - sl[1].start, height=sl[0].stop - sl[0].start)

    def _comp_of(self, col, a, b):
        r0 = self.band[0]
        ids = self.lab[a - r0:b - r0, col]
        ids = ids[ids > 0]
        return int(np.bincount(ids).argmax()) if len(ids) else 0

    def row_at(self, c, prev, mode, used=()):
        half = self.spec.get("half_spacing", 4)
        if mode in ("top", "bottom"):
            cc, rs = self.near(c, half)
            if not rs:
                return None
            a, b = min(rs) if mode == "top" else max(rs, key=lambda t: t[1])
            return cc, (a + b - 1) / 2, b - a, 0
        # chain: candidates from every column within +-half; a dot (a component narrower than
        # 1.5 dot spacings) counts once, at its centroid; a continuous stretch at each column
        dot_w = 3 * half
        best = {}
        for col in range(int(round(c - half)), int(round(c + half)) + 1):
            for a, b in self.cands(col):
                k = self._comp_of(col, a, b)
                info = self.comp.get(k)
                if info is not None and info["width"] <= dot_w:
                    cand = (info["col"], info["row"], float(info["height"]), k)
                    key = ("dot", k)
                else:
                    # a small blob (two or three dots run together) is marked as used once read
                    small = info is not None and info["width"] <= 2 * dot_w
                    cand = (float(col), (a + b - 1) / 2, float(b - a), k if small else 0)
                    key = ("run", col, a)
                if abs(cand[0] - c) <= half + 0.5:
                    best[key] = cand
        # a continuous stretch is read only at the column nearest the wanted one that has a run
        runs_ = [t for k, t in best.items() if k[0] == "run"]
        if runs_:
            dmin = min(abs(t[0] - c) for t in runs_)
            runs_ = [t for t in runs_ if abs(t[0] - c) == dmin]
        cands = [t for k, t in best.items() if k[0] == "dot"] + runs_
        fresh = [t for t in cands if t[3] == 0 or t[3] not in used]
        cands = fresh or cands
        if not cands:
            return None
        if prev is None:   # first reading: nearest in column, then farthest from the zero line
            return min(cands, key=lambda t: (round(abs(t[0] - c)), -abs(t[1] - self.base(t[0]))))
        return min(cands, key=lambda t: abs(t[1] - prev) + 2 * abs(t[0] - c))

    def read(self, at, mode="chain", label=""):
        """Read forward in x: the first reading takes the candidate nearest the wanted column (the
        one farthest from the zero line among equals); each later one the candidate nearest the
        previous reading, penalised by its distance from the wanted column; a dot is not read twice."""
        if mode == "chain":
            self._label()
        xs = [float(v) for v in at]
        order = sorted(range(len(xs)), key=lambda i: xs[i])
        got = {}
        prev = None
        used = set()
        for i in order:
            c = self.arrow + xs[i] * self.px_per_ms
            g = self.row_at(c, prev, mode, used)
            if g is not None:
                got[i] = (c,) + tuple(g[:3])
                prev = g[1]
                if g[3]:
                    used.add(g[3])
        # local slope (px of row per px of column) from the neighbouring readings
        seq = [i for i in order if i in got]
        slope = {}
        for k, i in enumerate(seq):
            a, b = seq[max(k - 1, 0)], seq[min(k + 1, len(seq) - 1)]
            dc = got[b][1] - got[a][1]
            slope[i] = abs(got[b][2] - got[a][2]) / dc if dc else 0.0
        res = {}
        for i in range(len(xs)):
            x = xs[i]
            if i not in got:
                c = self.arrow + x * self.px_per_ms
                res[i] = {"x": x, "y": None, "note": f"{label}: no trace found near column {c:.0f}"}
                continue
            c, cc, r, th = got[i]
            base = self.base(cc)
            y = (base - r) / self.px_per_unit
            # x uncertainty: the arrow's and time bar's placement (+-4 px) and the distance from
            # the wanted column to the column read (a gap between dots), times the local slope
            slope_px = slope[i] * (abs(cc - c) + 4)
            dpx = th / 4 + 3 + self.line_misfit + slope_px
            dy = dpx / self.px_per_unit + abs(y) * self.rel
            res[i] = {"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [cc, r],
                      "px_lo": r - dy * self.px_per_unit, "px_hi": r + dy * self.px_per_unit,
                      "note": f"{label}: trace row {r:.0f} (column {cc}), zero row {base:.0f}; "
                              f"current bar {self.ibar_px:.0f} px, 0.4 ms bar {self.tbar_px:.0f} px, "
                              f"window arrow at column {self.arrow:.0f}"}
        return [res[i] for i in range(len(xs))]
