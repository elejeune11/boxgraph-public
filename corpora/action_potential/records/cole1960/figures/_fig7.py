"""Fig. 7 (p. 10): (a) Eq. 6 lines for x = 4, 6, 10, 15, 25 with Eq. 7 circles; (b) Eq. 8 lines
for x = 4 and 6 with Eq. 9 circles. One crop holds both panels; panel b has no y axis of its own
and shares panel a's (the caption puts both on I/I_inf).

Calibration, all from the image:
- the x axis is the longest horizontal rule; its row is followed across the crop as
  row = p + s * column (the scan is tilted);
- the y axis of panel a is followed row by row: it bows by some 30 px over its height (the page
  is warped), so each row has its own axis column. Columns are shifted by the axis's offset at
  that row from its offset at the x axis before they are calibrated; the same shift is applied
  across the crop, which is an assumption for panel b, and a quarter of the shift is added to
  the interval;
- y ticks: short marks right of the axis; from the bottom they are 0.2, 0.4, 0.6, 0.8 and the
  top mark 1.0 (labels printed), with 0 at the x axis. y is fitted linearly in the row measured
  from the x axis at the same column; misfit at the ticks is part of every interval;
- x ticks: short marks standing on the x axis. The first four are panel a's 2, 4, 6, 8 (0 is the
  y axis), the next three panel b's 0, 0.5, 1.0 (labels printed).
- check: panel b starts at the end of a dashed line from panel a's 1.0 level; the y read at
  the dashed line is reported in the notes.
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
        hl = sorted(G.lines(m, "h", min_count=600), key=lambda t: -t[2])[0]
        self.xa = hl  # x axis: row = p + s c
        rx = lambda c: hl[0] + hl[1] * c  # noqa: E731
        self.rx = rx
        # y axis of panel a: start 100 px above the x axis at the leftmost thin run right of
        # the tick labels (the first run whose right neighbour region is light), then follow up
        r0 = int(rx(W * 0.1)) - 100
        runs = [(a, b) for a, b in G.runs(m[r0]) if 3 <= b - a <= 20]
        # the labels lie left of the axis: the axis is the run with the longest vertical extent
        best = None
        for a, b in runs:
            c = (a + b) / 2
            n = sum(m[r, int(c) - 3:int(c) + 4].any() for r in range(r0 - 300, r0, 10))
            if best is None or n > best[0]:
                best = (n, c)
        cols = {}
        c = best[1]
        for r in range(r0, 20, -5):
            rr = [(a + b) / 2 for a, b in G.runs(m[r, max(0, int(c) - 30):int(c) + 30]) if b - a <= 22]
            rr = [q + max(0, int(c) - 30) for q in rr]
            if rr:
                q = min(rr, key=lambda v: abs(v - c))
                if abs(q - c) < 8:
                    cols[r] = q
                    c = q
        rows = np.array(sorted(cols), float)
        self.ytop = rows.min()
        self.axis_fit = np.polyfit(rows, [cols[int(r)] for r in rows], 3)
        self.axis_res = float(np.max(np.abs(np.polyval(self.axis_fit, rows) - [cols[int(r)] for r in rows])))
        self.ax_col = lambda r: float(np.polyval(self.axis_fit, min(max(r, rows.min()), rx(0) + 5)))
        cax = self.ax_col(rx(0))
        self.cax = cax
        # y ticks: rows where 10..45 px right of the axis is all dark
        tick_rows = [r for r in range(int(rows.min()) - 5, int(rx(cax)) - 30)
                     if m[r, int(self.ax_col(r)) + 10:int(self.ax_col(r)) + 45].all()]
        yt = _groups(tick_rows)
        yt = sorted(yt, reverse=True)[:5]
        assert len(yt) == 5, yt
        vs = [r - hl[1] * (self.ax_col(r) - cax) for r in yt] + [rx(cax)]
        self.ya, self.yb, self.misy = G.fit(vs, [0.2, 0.4, 0.6, 0.8, 1.0, 0.0])
        # x ticks: columns where 15..40 px above the x axis is all dark, away from the y axis
        xt = [c for c in range(int(cax) + 40, W - 5) if m[int(rx(c)) - 40:int(rx(c)) - 15, c].all()]
        xt = _groups(xt, gap=3)
        # panel a's ticks are evenly spaced from the y axis (0, 2, 4, 6, 8): take the candidate
        # for 2 whose multiples all have a candidate within 8 px; other candidates are circles
        # or curves near the axis. Panel b's are the next three evenly spaced candidates.
        self.xta = None
        for c2 in xt:
            d = c2 - cax
            if d <= 50:
                continue
            got = []
            for k in (1, 2, 3, 4):
                near = [q for q in xt if abs(q - (cax + k * d)) < 15]
                if not near:
                    break
                got.append(near[0])
            if len(got) == 4:
                self.xta = got
                break
        assert self.xta, xt
        rest = [q for q in xt if q > self.xta[-1] + 50]
        self.xtb = None
        for i in range(len(rest)):
            for j in range(i + 1, len(rest)):
                d = rest[j] - rest[i]
                near = [q for q in rest if abs(q - (rest[j] + d)) < 8]
                if near and d > 200:
                    self.xtb = [rest[i], rest[j], near[0]]
                    break
            if self.xtb:
                break
        assert self.xtb, rest
        self.aa, self.ab, self.misxa = G.fit([cax] + self.xta, [0, 2, 4, 6, 8])
        self.ba, self.bb, self.misxb = G.fit(self.xtb, [0, 0.5, 1.0])

    def shift(self, r):
        return self.ax_col(r) - self.cax

    def y(self, c, r):
        v = r - self.xa[1] * (c - self.cax)
        return self.ya + self.yb * v

    def row_of(self, y, c):
        v = (y - self.ya) / self.yb
        return v + self.xa[1] * (c - self.cax)

    def xa_(self, c, r):
        return self.aa + self.ab * (c - self.shift(r))

    def col_a(self, x, r):
        return (x - self.aa) / self.ab + self.shift(r)

    def xb_(self, c, r):
        return self.ba + self.bb * (c - self.shift(r))

    def col_b(self, x, r):
        return (x - self.ba) / self.bb + self.shift(r)


def holes(mask, area=(60, 900), side=(8, 45), link=16, min_piece=10):
    """Open circles as the light holes they enclose (pieces joined when a line splits one)."""
    hole = ndi.binary_fill_holes(mask) & ~mask
    lab, n = ndi.label(hole)
    pieces = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        ys, xs = np.nonzero(lab[sl] == i)
        if len(xs) >= min_piece:
            pieces.append([xs + sl[1].start, ys + sl[0].start])
    groups = []
    for p in pieces:
        c = (p[0].mean(), p[1].mean())
        hit = [k for k, g in enumerate(groups)
               if any(np.hypot(c[0] - q[0].mean(), c[1] - q[1].mean()) < link for q in g)]
        new = [p] + [q for k in hit for q in groups[k]]
        groups = [g for k, g in enumerate(groups) if k not in hit] + [new]
    out = []
    for g in groups:
        xs = np.concatenate([q[0] for q in g])
        ys = np.concatenate([q[1] for q in g])
        w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
        if (area[0] <= len(xs) <= area[1] and side[0] <= min(w, h) and max(w, h) <= side[1]
                and max(w, h) < 1.6 * min(w, h) and len(xs) >= 0.65 * w * h):
            out.append(((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, len(xs)))
    return out


def fill_small(mask, max_area=600):
    """The mask with its small holes (the insides of circles) filled; large enclosed regions
    (between the axes and a curve) are left open."""
    hole = ndi.binary_fill_holes(mask) & ~mask
    lab, n = ndi.label(hole)
    if n == 0:
        return mask.copy()
    sizes = ndi.sum(hole, lab, range(1, n + 1))
    small = np.zeros(n + 1, bool)
    small[1:] = sizes <= max_area
    return mask | small[lab]


A_LABELS = ["4", "6", "10", "15", "25"]   # panel a's lines, left to right (as the arrows label them)
B_LABELS = ["4", "6"]                     # panel b's lines, top to bottom (as labelled)


def circles(cal):
    """All circles in the plot: holes of a circle's size, round, filling most of their box
    (the triangular hole of the label 4 fills about half), right of the y axis."""
    out = []
    for c, r, n in holes(cal.mask, area=(120, 450)):
        if c < cal.cax + 30 or r > cal.rx(c) - 5:
            continue
        out.append((c, r))
    return out


def a_runs(cal, r, filled):
    """Crossings of panel a's lines with row r: thin dark runs right of the y-axis ticks and
    left of the 8 tick (a circle, filled in, is one wider run)."""
    lo = int(cal.ax_col(r)) + 90
    hi = int(cal.xta[-1]) + 20
    out = []
    for a, b in G.runs(filled[int(round(r)), lo:hi]):
        if b - a < 70:
            out.append((a + lo, b + lo))
    return out


def lines_a(image, at, k):
    """Panel a, line k (0..4 = x 4, 6, 10, 15, 25): t/tau where the line crosses each level
    I/I_inf in `at`. A level is read only where exactly five crossings are found."""
    cal = Cal(image)
    filled = fill_small(cal.mask)
    out = []
    cmid = cal.col_a(3.0, cal.rx(cal.cax))
    for yv in at:
        yv = float(yv)
        r = cal.row_of(yv, cmid)
        runs = a_runs(cal, r, filled)
        if len(runs) != 5:
            out.append({"x": yv, "y": None, "note": f"x = {A_LABELS[k]}: {len(runs)} crossings at this level, not five"})
            continue
        a, b = runs[k]
        c = (a + b) / 2
        r = cal.row_of(yv, c)  # refine the row at the crossing's own column
        runs = a_runs(cal, r, filled)
        if len(runs) != 5:
            out.append({"x": yv, "y": None, "note": f"x = {A_LABELS[k]}: crossings change at the refined row"})
            continue
        a, b = runs[k]
        c = (a + b) / 2
        t = cal.xa_(c, r)
        half = (b - a) / 2 * abs(cal.ab)
        dt = half + cal.misxa + 0.25 * abs(cal.shift(r) * cal.ab) + abs(cal.ab) * 1.0
        out.append({"x": yv, "y": float(t), "lo": float(t - dt), "hi": float(t + dt), "px": [float(c), float(r)],
                    "note": f"x = {A_LABELS[k]}: centre of the crossing run; interval: half the run, the x misfit, a quarter of the warp shift and 1 px"})
    return out


def circles_a(image, k):
    """Panel a, circles on line k (0..3): each circle goes to the line whose crossing of the
    circle's row is nearest its centre."""
    cal = Cal(image)
    filled = fill_small(cal.mask)
    # trace the five lines: every row (step 3 px) where exactly five crossings are found
    traces = [[] for _ in range(5)]
    top = int(cal.row_of(0.985, cal.cax))
    bot = int(cal.rx(cal.cax)) - 40
    for r in range(top, bot, 3):
        runs = a_runs(cal, r, filled)
        if len(runs) == 5:
            for j, (a, b) in enumerate(runs):
                traces[j].append(((a + b) / 2, r))
    traces = [np.array(t, float) for t in traces]
    out = []
    for c, r in circles(cal):
        if c > cal.xta[-1] + 20:
            continue
        # nearest line in the plane; a circle less than twice as near one line as another
        # (near the top, where the lines bunch) is left out
        d = sorted((float(np.min(np.hypot(t[:, 0] - c, t[:, 1] - r))), j) for j, t in enumerate(traces) if len(t))
        if len(d) < 2 or d[1][0] < 2.0 * d[0][0] or d[0][0] > 25:
            continue
        if d[0][1] != k:
            continue
        t, y = cal.xa_(c, r), cal.y(c, r)
        dy = 2 * abs(cal.yb) + cal.misy
        out.append({"x": float(t), "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "note": f"circle on line x = {A_LABELS[k]}; interval: 2 px of centring and the y misfit (x carries the warp shift too)"})
    out.sort(key=lambda d: d["x"])
    return out


def _b_mask(cal):
    m = cal.mask.copy()
    H, W = m.shape
    rr, cc = np.mgrid[0:H, 0:W]
    for c, r in circles(cal):
        if c > cal.xtb[0] - 30:
            m &= (rr - r) ** 2 + (cc - c) ** 2 > 24 ** 2
    return m


def b_runs(cal, m, c):
    top = int(cal.row_of(0.985, c))
    bot = int(cal.rx(c)) - 12
    out = []
    for a, b in G.runs(m[top:bot, int(round(c))]):
        if b - a < 120:
            out.append((a + top, b + top))
    return out


def lines_b(image, at, k):
    """Panel b, line k (0 = x 4, upper; 1 = x 6, lower), with the circles erased: I/I_inf at
    each t/tau. Read only where exactly two crossings are found in the column."""
    cal = Cal(image)
    m = _b_mask(cal)
    out = []
    for tv in at:
        tv = float(tv)
        r0 = cal.row_of(0.3, cal.xtb[1])
        c = cal.col_b(tv, r0)
        runs = b_runs(cal, m, c)
        if len(runs) == 2:
            a, b = runs[k]
            r = (a + b) / 2
            c = cal.col_b(tv, r)  # refine the column at the crossing's own row
            runs = b_runs(cal, m, c)
        if len(runs) != 2:
            out.append({"x": tv, "y": None, "note": f"x = {B_LABELS[k]}: {len(runs)} crossings in this column, not two"})
            continue
        a, b = runs[k]
        r = (a + b) / 2
        y = cal.y(c, r)
        dy = abs(cal.yb) * ((b - a) / 2 + 1) + cal.misy
        out.append({"x": tv, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "px_lo": float(r - (b - a) / 2 - 1), "px_hi": float(r + (b - a) / 2 + 1),
                    "note": f"x = {B_LABELS[k]}: centre of the crossing run; interval: half the run, 1 px and the y misfit"})
    return out


def circles_b(image, k):
    """Panel b, circles of Eq. 9 for x = 4 (k = 0) or 6 (k = 1): each circle goes to the line
    (traced in its own column, circles erased) nearer its centre. The circle at t = 0, where
    both curves start at 1, belongs to both and is left out."""
    cal = Cal(image)
    m = _b_mask(cal)
    out = []
    for c, r in circles(cal):
        if c < cal.xtb[0] - 30:
            continue
        y = cal.y(c, r)
        if y > 0.97:
            continue
        runs = b_runs(cal, m, c)
        if len(runs) != 2:
            continue
        # distance in log I to each line at the circle's column; a circle about as far from
        # both (ratio within 1.5) cannot be assigned and is left out
        ly = [cal.y(c, (a + b) / 2) for a, b in runs]
        d = [abs(np.log(max(y, 1e-4) / max(q, 1e-4))) for q in ly]
        j = int(np.argmin(d))
        if d[1 - j] < 1.5 * d[j]:
            continue
        if j != k:
            continue
        t = cal.xb_(c, r)
        dy = 2 * abs(cal.yb) + cal.misy
        out.append({"x": float(t), "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "note": f"circle (Eq. 9) nearer the x = {B_LABELS[k]} line; interval: 2 px of centring and the y misfit"})
    out.sort(key=lambda d: d["x"])
    return out


def dashed_check(cal):
    """y at the dashed 1.0 line just left of panel b's 0 tick."""
    c = int(cal.xtb[0]) - 60
    col = cal.mask[: int(cal.rx(c)) - 100, c]
    rr = [r for r in range(len(col)) if col[r]]
    if not rr:
        return None
    r = float(np.mean(_groups(rr)[:1]))
    return cal.y(c, r)
