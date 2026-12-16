"""Fig. 2 (p. 4): I/I_inf against t/tau on log-log axes; points from four 1956 axons, open
circles from HH IV Fig. 3, the solid line (Eq. 4, power 6) and the broken line (Eq. 2, power 4).

Calibration (see _grid.py): the four vertical rules are the frame's left side (printed 0.3),
the grid line at 1.0, the grid line at 3.0 and the frame's right side (10); the three
horizontal rules are the frame's top (1.0), the grid line at 0.1 and the frame's bottom (0.01).
The scan is sheared (the rules are not parallel), so each rule keeps its own slope and a point
is calibrated against the rules' positions at its own row (for x) and column (for y), on log10.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_grid", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_grid.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)

# the points are about 20 px across at 600 dpi, the lines about 12 px wide: an opening by a
# disk 15 px across removes the lines and keeps the points
_yy, _xx = np.mgrid[-7:8, -7:8]
DISK = _xx * _xx + _yy * _yy <= 7.2 ** 2

XL = [0.3, 1.0, 3.0, 10.0]
YL = [1.0, 0.1, 0.01]


class Cal:
    def __init__(self, image):
        self.mask = G.dark_mask(image)
        m = self.mask.copy()
        H = m.shape[0]
        self.vl = G.lines(m, "v")
        self.hl = G.lines(m, "h")
        # rules: the four longest vertical and three longest horizontal, in order
        self.vl = sorted(sorted(self.vl, key=lambda t: -t[2])[:4])
        self.hl = sorted(sorted(self.hl, key=lambda t: -t[2])[:3])
        assert len(self.vl) == 4 and len(self.hl) == 3, (self.vl, self.hl)
        self.H = H
        # misfit at the middle of the plot
        rmid = (self.hl[0][0] + self.hl[-1][0]) / 2
        cmid = (self.vl[0][0] + self.vl[-1][0]) / 2
        _, _, self.misx = G.fit([G.at_row(v, rmid) for v in self.vl], XL, log=True)
        _, _, self.misy = G.fit([G.at_row(h, cmid) for h in self.hl], YL, log=True)

    def xfit(self, r):
        a, b, _ = G.fit([G.at_row(v, r) for v in self.vl], XL, log=True)
        return a, b

    def yfit(self, c):
        a, b, _ = G.fit([G.at_row(h, c) for h in self.hl], YL, log=True)
        return a, b

    def lx(self, c, r):
        a, b = self.xfit(r)
        return a + b * c

    def ly(self, c, r):
        a, b = self.yfit(c)
        return a + b * r

    def col_of(self, lx, r):
        a, b = self.xfit(r)
        return (lx - a) / b

    def row_of(self, ly, c):
        a, b = self.yfit(c)
        return (ly - a) / b

    def rule_mask(self, half=5):
        """Pixels within `half` of any rule."""
        H, W = self.mask.shape
        rr, cc = np.mgrid[0:H, 0:W]
        out = np.zeros((H, W), bool)
        for p, s, _ in self.vl:
            out |= np.abs(cc - (p + s * rr)) <= half
        for p, s, _ in self.hl:
            out |= np.abs(rr - (p + s * cc)) <= half
        return out


def inside(cal, c, r, below=60):
    """Within the frame's columns, between its top and `below` px under its bottom."""
    return (G.at_row(cal.vl[0], r) + 8 < c < G.at_row(cal.vl[-1], r) - 8
            and G.at_row(cal.hl[0], c) + 8 < r < G.at_row(cal.hl[-1], c) + below)


def value(cal, c, r, dpx):
    """Calibrated point with a 95% interval from dpx pixels of centring plus the misfit."""
    lx, ly = cal.lx(c, r), cal.ly(c, r)
    a, b = cal.yfit(c)
    dly = abs(b) * dpx + cal.misy
    return 10 ** lx, 10 ** ly, 10 ** (ly - dly), 10 ** (ly + dly)


def hole_centres(mask, min_piece=25, link=24, area=(200, 900), side=(18, 40)):
    """Open circles as the light holes they enclose. A circle crossed by the solid line
    encloses two or more pieces: pieces of at least min_piece px whose centroids lie within
    `link` px of each other are joined. A joined hole counts as a circle when its area and
    the sides of its bounding box fit one circle's inside (letters and gaps between
    touching points are smaller or not round)."""
    holes = ndi.binary_fill_holes(mask) & ~mask
    lab, n = ndi.label(holes)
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
        if area[0] <= len(xs) <= area[1] and side[0] <= min(w, h) and max(w, h) <= side[1]:
            out.append(((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2))
    return out


def circles(image):
    """Open circles enclosing a clear hole (see hole_centres); circles filled in by
    overlapping points in the dense band cannot be told apart and are left out."""
    cal = Cal(image)
    found = [(c, r) for c, r in hole_centres(cal.mask) if inside(cal, c, r)]
    out = []
    for c, r in sorted(found):
        x, y, lo, hi = value(cal, c, r, 2.0)
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [c, r],
                    "note": "open circle (HH IV); centre of the ring, 2 px of centring plus the calibration misfit"})
    return out


def dots(image):
    """Filled points: dark blobs left after removing the rules and the circles and opening
    away the thin lines. A blob of about one point's area is one point; a blob of two to
    four points' area is split by k-means into that many; larger blobs (the dense band near
    the solid line above I/I_inf = 0.1) cannot be separated and are left out."""
    cal = Cal(image)
    m = cal.mask & ~cal.rule_mask(4)
    H, W = m.shape
    rr, cc = np.mgrid[0:H, 0:W]
    for c, r in [(d["px"][0], d["px"][1]) for d in circles(image)]:
        m &= (rr - r) ** 2 + (cc - c) ** 2 > 22 ** 2
    op = ndi.binary_opening(m, structure=DISK)
    lab, n = ndi.label(op)
    olab, _ = ndi.label(m)
    oobj = ndi.find_objects(olab)
    blobs = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        sub = lab[sl] == i
        ys, xs = np.nonzero(sub)
        ys = ys + sl[0].start
        xs = xs + sl[1].start
        c, r = xs.mean(), ys.mean()
        if not inside(cal, c, r, below=400):
            continue
        # strokes (dashes, pieces of lines): thin across their long axis
        if len(xs) > 8:
            ev = np.linalg.eigvalsh(np.cov(np.c_[xs, ys].T))
            if np.sqrt(max(ev[0], 0)) < 4.3 and ev[1] > 4.8 * ev[0]:
                continue
        # letters (the labels x = 4, x = 6 and the tick labels): the blob's whole dark
        # component is glyph-sized and fills little of its box
        j = olab[ys[0], xs[0]]
        osl = oobj[j - 1]
        oh, ow = osl[0].stop - osl[0].start, osl[1].stop - osl[1].start
        fill = (olab[osl] == j).sum() / (oh * ow)
        if 24 <= max(oh, ow) <= 60 and fill < 0.5:
            continue
        if r > G.at_row(cal.hl[-1], c) + 8 and c > G.at_row(cal.vl[1], r) - 70:
            continue  # under the frame near the 1.0 label
        if r > G.at_row(cal.hl[-1], c) + 8 and c < G.at_row(cal.vl[0], r) + 100:
            continue  # under the frame at the 0.3 label
        blobs.append((len(xs), xs, ys))
    areas = np.array([b[0] for b in blobs])
    single = float(np.median(areas[(areas > 60) & (areas < 400)]))
    # a lone round point of area A has a positional spread of sqrt(A / (4 pi)) along any axis
    single_sd = float(np.sqrt(single / (4 * np.pi)))
    out = []
    for a, xs, ys in blobs:
        k = int(round(a / single))
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        if a < 0.65 * single:
            continue
        if k <= 1:
            ev = np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(np.c_[xs, ys].T)), 0))
            if max(h, w) > 2.0 * min(h, w) or ev[0] < 0.88 * single_sd or ev[1] > 1.25 * ev[0]:
                continue  # not a round point: a piece of a line or a letter
            pts = [(xs.mean(), ys.mean())]
        elif k <= 4:
            pts = _kmeans(xs, ys, k)
        else:
            continue
        for c, r in pts:
            x, y, lo, hi = value(cal, c, r, 2.5 if k > 1 else 1.5)
            out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(c), float(r)],
                        "note": ("point" if k <= 1 else f"one of {k} touching points split by area") +
                        "; the interval is the centring plus the calibration misfit"})
    out.sort(key=lambda d: (d["x"], d["y"]))
    return out, single


def _kmeans(xs, ys, k, it=30):
    p = np.c_[xs, ys].astype(float)
    order = np.argsort(p[:, 1] if np.ptp(ys) > np.ptp(xs) else p[:, 0])
    cen = np.array([p[order[int((j + 0.5) * len(p) / k)]] for j in range(k)])
    for _ in range(it):
        d = ((p[:, None, :] - cen[None]) ** 2).sum(-1)
        lab = d.argmin(1)
        cen = np.array([p[lab == j].mean(0) if (lab == j).any() else cen[j] for j in range(k)])
    return [tuple(c) for c in cen]


def line_mask(image, cal):
    """Thin strokes only: the dark mask less the rules, the filled points (the opening's
    survivors, dilated) and the circles."""
    m = cal.mask & ~cal.rule_mask(4)
    op = ndi.binary_dilation(ndi.binary_opening(m, structure=DISK), iterations=3)
    m &= ~op
    H, W = m.shape
    rr, cc = np.mgrid[0:H, 0:W]
    for d in circles(image):
        c, r = d["px"]
        m &= (rr - r) ** 2 + (cc - c) ** 2 > 22 ** 2
    return m


def track(m, r_start, c_start, r_end, pick, max_step=12, max_gap=60, max_w=40):
    """Follow a steep stroke row by row from r_start toward r_end (upward when r_end < r_start).
    In each row the dark runs narrower than max_w are found (a wider run is the stroke merged
    with something else, and is skipped as a gap); the one chosen by pick(runs, c_expected)
    within max_step of the expected column is taken. Returns {row: column centre}."""
    step = -1 if r_end < r_start else 1
    pts = {}
    c_prev, slope, gap = c_start, 0.0, 0
    for r in range(r_start, r_end, step):
        runs = [(a, b) for a, b in G.runs(m[r]) if b - a < max_w]
        exp = c_prev + slope * gap if gap else c_prev
        cand = [(a + b) / 2 for a, b in runs if abs((a + b) / 2 - exp) <= max_step + gap * 0.5]
        if not cand:
            gap += 1
            if gap > max_gap:
                break
            continue
        c = pick(cand, exp)
        if pts:
            rs = sorted(pts)[-40:] if step > 0 else sorted(pts)[:40]
            if len(rs) >= 10:
                slope = float(np.polyfit(rs, [pts[q] for q in rs], 1)[0]) * step
        pts[r] = c
        c_prev, gap = c, 0
        c_prev = c
    return pts


def read_track(cal, pts, at, label):
    """Read a tracked stroke at the x values `at`: the stroke's points within 30 px of the
    column of each x (at that point's row) are fitted with a straight line (column against
    row); the value is where that line meets the column of x."""
    rows = np.array(sorted(pts), float)
    cols = np.array([pts[int(r)] for r in rows])
    lxs = np.array([cal.lx(c, r) for c, r in zip(cols, rows)])
    out = []
    for xv in at:
        lx = np.log10(float(xv))
        sel = np.abs(lxs - lx) < 30 * abs(cal.xfit(rows.mean())[1])
        if sel.sum() < 6:
            out.append({"x": float(xv), "y": None, "note": f"{label}: no stroke found within 30 px of this x"})
            continue
        # stroke column against row: fit row as function of log x locally
        A = np.polyfit(lxs[sel], rows[sel], 1)
        r = float(np.polyval(A, lx))
        c = float(cal.col_of(lx, r))
        res = float(np.max(np.abs(np.polyval(A, lxs[sel]) - rows[sel])))
        ly = cal.ly(c, r)
        a, b = cal.yfit(c)
        dly = abs(b) * (2.5 + res) + cal.misy
        out.append({"x": float(xv), "y": 10 ** ly, "lo": 10 ** (ly - dly), "hi": 10 ** (ly + dly),
                    "px": [c, r], "px_lo": r - 2.5 - res, "px_hi": r + 2.5 + res,
                    "note": f"{label}; interval: half the stroke width, the local fit residual and the calibration misfit"})
    return out


def solid(image, at):
    """The solid line (Eq. 4). Found below the frame, where it is the only stroke left of the
    1.0 rule once the points are removed, and followed upward to the 0.1 rule."""
    cal = Cal(image)
    m = cal.mask & ~cal.rule_mask(4)
    H = m.shape[0]

    def cents(r):
        return [(a + b) / 2 for a, b in G.runs(m[r]) if 6 <= b - a < 22
                and G.at_row(cal.vl[0], r) < (a + b) / 2 < G.at_row(cal.vl[1], r)]

    # start: the lowest stroke left of the 1.0 rule that continues 40 and 80 rows higher
    # within a few px per row (a point is only about 20 rows tall)
    start = None
    for r in range(H - 3, H - 400, -1):
        for c in cents(r):
            up1 = [q for q in cents(r - 40) if abs(q - c) < 40]
            up2 = [q for q in cents(r - 80) if abs(q - c) < 80]
            if up1 and up2 and abs((up2[0] - up1[0]) - (up1[0] - c)) < 6:
                start = (r, c)
                break
        if start:
            break
    r_end = int(G.at_row(cal.hl[1], start[1])) - 150
    pts = track(m, start[0], start[1], r_end, lambda cand, e: min(cand, key=lambda c: abs(c - e)), max_step=6, max_w=18)
    # a point touching the line drags the run centre: drop rows more than 4 px off a
    # running straight-line fit over 60 rows
    rows = np.array(sorted(pts))
    keep = {}
    for r in rows:
        near = rows[np.abs(rows - r) <= 60]
        A = np.polyfit(near, [pts[q] for q in near], 1)
        if abs(np.polyval(A, r) - pts[r]) <= 4:
            keep[int(r)] = pts[r]
    return read_track(cal, keep, at, "solid line (Eq. 4)")


def broken(image, at):
    """The broken line (Eq. 2). Found just above the frame's bottom as the leftmost stroke
    inside the frame, and followed upward dash by dash."""
    cal = Cal(image)
    m = line_mask(image, cal)
    c0 = G.at_row(cal.vl[0], 0)
    rb = int(G.at_row(cal.hl[-1], c0 + 100)) - 10
    start = None
    for r in range(rb, rb - 200, -1):
        runs = [(a, b) for a, b in G.runs(m[r]) if b - a < 20 and (a + b) / 2 > G.at_row(cal.vl[0], r) + 10]
        if runs:
            start = (r, (runs[0][0] + runs[0][1]) / 2)
            break
    pts = track(m, start[0], start[1], int(G.at_row(cal.hl[0], 0)) + 120,
                lambda cand, e: min(cand, key=lambda c: abs(c - e)), max_step=10, max_gap=80)
    return read_track(cal, pts, at, "broken line (Eq. 2)")


def ring_centres(mask, R=16, stroke=4):
    """Open circles: positions where a ring of radius R is dark nearly all round and the
    inside (radius < R - stroke - 2) is mostly light."""
    H, W = mask.shape
    ang = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    m = mask.astype(float)
    # ring score by shifted sums
    ring = np.zeros((H, W))
    for a in ang:
        dy, dx = int(round(R * np.sin(a))), int(round(R * np.cos(a)))
        ring += np.roll(np.roll(m, -dy, 0), -dx, 1)
    ring /= len(ang)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    inner = (xx * xx + yy * yy) <= (R - stroke - 2) ** 2
    ins = ndi.correlate(m, inner.astype(float), mode="constant") / inner.sum()
    cand = (ring > 0.85) & (ins < 0.45)
    lab, n = ndi.label(cand)
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        w = ring[rr, cc]
        out.append((float((cc * w).sum() / w.sum()), float((rr * w).sum() / w.sum())))
    return out
