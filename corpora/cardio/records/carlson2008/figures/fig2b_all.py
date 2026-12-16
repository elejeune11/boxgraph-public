"""This reading: Fig. 2B (p. 4), the heavy line (all three responses), WHICH = "all".
The Fig. 2B box has the same labelled ends (0-200 mmHg, 0.0-3.0) and inward ticks as
Fig. 2A, so the Fig. 2A code below applies unchanged.
Fig. 2A (p. 4): seven curves, told apart by line style. The box spans exactly the
labelled axis ends (x 0 to 200 mmHg, y 0.0 to 3.0), so its spines are calibration marks;
the inward ticks at 50, 100, 150 mmHg and 0.5..2.5 are added as further marks.

Each curve is found from a seed fixed by the figure's own structure (a window of the plot
where that curve is the lowest, highest or leftmost line, or, for the heavy line, the
only thing left after a morphological opening wider than a thin line), then followed
column by column along its recent slope, bridging the gaps of dashed lines. Columns where
another line comes within a line width of the followed one are marked ambiguous and left
unread. A position that falls in a dash gap is interpolated between the dash ends on
either side, with the interval widened by the slope change across the gap.

  passive   thin solid straight line: the leftmost line in the row at perfusion 2.9
  myoshear  long dash ("Myo + shear"): the lowest line in columns 60-70 mmHg
  myo       dash-dot ("Myo"): the lowest dash in columns 25-35 mmHg
  shearmeta medium dash ("Shear + meta"): on the dashes alone (the mask without its long
            connected pieces), the lowest dash with perfusion 0.7-0.95 in columns 52-60
            mmHg, and the topmost with perfusion 1.15-1.5 in columns 150-165 mmHg
  myometa   thin solid ("Myo + meta"): the topmost line with perfusion 0.85-1.0 in
            columns 55-65 mmHg, and the lowest with perfusion 0.95-1.3 in columns
            140-150 mmHg, each followed only until another line comes near
  all       heavy solid ("Myo, shear + meta"): the opened (heavy-only) mask, seeded at its
            lowest-left blob below perfusion 0.5
"""
import math

import numpy as np
from scipy import ndimage

from boxgraph import digitize as D

WHICH = "all"
Y_TOP = 3.0
OPEN_K = 15     # px: wider than a thin line (about 11 px), narrower than the heavy one


def _groups(idx):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i != cur[-1] + 1):
            out.append((cur[0], cur[-1]))
            cur = []
        if i is not None:
            cur.append(i)
    return out


def _calibrate(image):
    gray = image.astype(float).mean(axis=2)
    d = gray < D.dark_threshold(gray)
    H, W = d.shape
    rowfrac, colfrac = d.mean(axis=1), d.mean(axis=0)
    rows = _groups([r for r in range(H) if rowfrac[r] > 0.45])
    cols = _groups([c for c in range(W) if colfrac[c] > 0.45])
    if len(rows) < 2 or len(cols) < 2:
        raise D.CalibrationError(f"spines found: {len(rows)} rows, {len(cols)} columns")
    top, bot, left, right = rows[0], rows[-1], cols[0], cols[-1]
    mid = lambda g: (g[0] + g[1]) / 2 + 0.5  # noqa: E731
    band = d[bot[0] - 25:bot[0] - 4, :]
    xt = [mid(g) for g in _groups([c for c in range(left[1] + 10, right[0] - 10) if band[:, c].all()])]
    band = d[:, left[1] + 4:left[1] + 25]
    yt = sorted((mid(g) for g in _groups([r for r in range(top[1] + 10, bot[0] - 10) if band[r, :].all()])), reverse=True)
    xmarks = [(mid(left), 0.0), (mid(right), 200.0)]
    if len(xt) == 3:
        xmarks += list(zip(xt, (50.0, 100.0, 150.0)))
    n = int(round(Y_TOP / 0.5)) - 1
    ymarks = [(mid(bot), 0.0), (mid(top), Y_TOP)]
    if len(yt) == n:
        ymarks += list(zip(yt, [0.5 * (i + 1) for i in range(n)]))
    xa, ya = D.Axis("linear", xmarks), D.Axis("linear", ymarks)
    inner = np.zeros_like(d)
    inner[top[1] + 30:bot[0] - 30, left[1] + 30:right[0] - 30] = d[top[1] + 30:bot[0] - 30, left[1] + 30:right[0] - 30]
    half = (left[1] - left[0] + 1) / 2   # a thin line is drawn as wide as the spines
    return xa, ya, inner, half


_LAB = {}


def _comp_slope(m, c, r, win=60):
    key = id(m)
    if key not in _LAB:
        _LAB.clear()
        _LAB[key] = (m, ndimage.label(m)[0])
    lab = _LAB[key][1]
    k = lab[int(round(r)), c] if m[int(round(r)), c] else 0
    if not k:
        return 0.0, 0
    sub = lab[max(0, int(r) - 150):int(r) + 150, max(0, c - win):c + win]
    rr, cc = np.nonzero(sub == k)
    width = cc.max() - cc.min() + 1 if len(cc) else 0
    if len(cc) < 10 or width < 5:
        return 0.0, width
    kk = np.polyfit(cc, rr, 1)[0]
    return float(kk), int(width)


def _lowest(m, xa, ya, x0, x1, y0, y1, min_width=30, pick=max):
    """The lowest (pick=max row) run with value in [y0, y1] over columns x0..x1 whose
    connected piece is at least min_width wide."""
    best = None
    for c in range(int(xa.to_pixel(x0)), int(xa.to_pixel(x1))):
        runs = [r for r in D._column_center(m, c) if y0 <= ya.to_value(r[0]) <= y1]
        if not runs:
            continue
        r = pick(runs, key=lambda q: q[0])
        k, w = _comp_slope(m, c, r[0])
        if w >= min_width and (best is None or pick(best[1], r[0]) != best[1]):
            best = (c, r[0], k)
    return best


def _track(m, c0, r0, k0, half, max_gap, amb_limit):
    W = m.shape[1]
    path = {c0: (r0, half, False)}
    for step in (1, -1):
        hist, c, last, amb_run = [(c0, r0)], c0, c0, 0
        while 0 <= c + step < W:
            c += step
            if abs(c - last) > max_gap + amb_run or amb_run > amb_limit:
                break
            near = [p for p in hist[-400:] if abs(p[0] - c) <= 160]
            if len(near) >= 12 and (max(p[0] for p in near) - min(p[0] for p in near)) >= 40:
                k, b = np.polyfit([p[0] for p in near], [p[1] for p in near], 1)
                pred = k * c + b
            else:
                k = k0
                pred = hist[-1][1] + k0 * (c - hist[-1][0])
            expect = half * math.sqrt(1 + k * k)
            reach = 6 + 0.4 * expect + 0.03 * abs(c - last) * (1 + abs(k))
            runs = D._column_center(m, c)
            cand = [r for r in runs if abs(r[0] - pred) <= reach + r[1]]
            if not cand:
                continue
            if len(cand) == 1 and cand[0][1] <= 1.6 * expect + 3:
                close = [r for r in runs if r is not cand[0] and abs(r[0] - cand[0][0]) - r[1] - cand[0][1] < 2 * half]
                path[c] = (cand[0][0], cand[0][1], bool(close))
                hist.append((c, cand[0][0]))
                last, amb_run = c, 0
            else:
                path[c] = (pred, None, True)
                amb_run += 1
    return path


def _track_heavy(hm, c0, r0, half):
    """The heavy line is the only line left in the opened mask: follow the run nearest
    the last point in each column (a vertex may turn the line sharply)."""
    W = hm.shape[1]
    path = {c0: (r0, half, False)}
    for step in (1, -1):
        c, r, gap = c0, r0, 0
        while 0 <= c + step < W and gap <= 6:
            c += step
            runs = [q for q in D._column_center(hm, c) if abs(q[0] - r) <= 6 * half + q[1]]
            if not runs:
                gap += 1
                continue
            q = min(runs, key=lambda q: abs(q[0] - r))
            path[c] = (q[0], q[1], len(runs) > 1)
            r, gap = q[0], 0
    return path


def _heavy(m):
    return ndimage.binary_opening(m, structure=np.ones((OPEN_K, OPEN_K), bool))


def _dashes(m):
    """The mask without its long connected pieces (solid lines and the arrows joined to
    them): what is left are the dashes and dots of the broken lines, and lettering."""
    lab, n = ndimage.label(m)
    keep = np.zeros(n + 1, bool)
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        keep[i] = (sl[1].stop - sl[1].start) <= 300 and (sl[0].stop - sl[0].start) <= 300
    keep[0] = False
    return keep[lab]


def _heavy_path(m, xa, ya, half):
    hm = _heavy(m)
    for c in range(int(xa.to_pixel(10)), int(xa.to_pixel(40))):
        runs = [r for r in D._column_center(hm, c) if ya.to_value(r[0]) < 0.5]
        if runs:
            return _track_heavy(hm, c, runs[0][0], 2 * half)
    raise D.CalibrationError("no heavy line below perfusion 0.5 at 10-40 mmHg")


def _paths(m, xa, ya, half):
    """The followed path(s) of WHICH: a list of column -> (centre, half, ambiguous)."""
    if WHICH == "passive":
        row = int(round(ya.to_pixel(2.9)))
        g = _groups(list(np.nonzero(m[row])[0]))[0]
        c = int((g[0] + g[1]) / 2)
        k, _ = _comp_slope(m, c, row)
        return [_track(m, c, float(row), k, half, 12, 20)]
    if WHICH == "all":
        return [_heavy_path(m, xa, ya, half)]
    if WHICH == "myometa":
        out = []
        for x0, x1, y0, y1, pick in ((55, 65, 0.85, 1.0, min), (140, 150, 0.95, 1.3, max)):
            s = _lowest(m, xa, ya, x0, x1, y0, y1, pick=pick)
            out.append(_track(m, s[0], s[1], s[2], half, 12, 20))
        return out
    if WHICH in ("myoshear", "myo"):
        # these two dashed lines stand apart from the solid ones: followed on the full mask,
        # bridging dash gaps and the crossing at (100, 1)
        x0, x1 = (60, 70) if WHICH == "myoshear" else (25, 35)
        s = _lowest(m, xa, ya, x0, x1, 0.0, 3.0)
        return [_track(m, s[0], s[1], s[2], half, 130, 400)]
    # shear + meta runs close to the heavy line: followed on the dashes alone (left and
    # right of the crossing), and on the full mask leftwards from the right-hand seed
    # only until another line comes near
    md = _dashes(m)
    out = []
    for x0, x1, y0, y1, pick in ((52, 60, 0.7, 0.95, max), (150, 165, 1.15, 1.5, min)):
        s = _lowest(md, xa, ya, x0, x1, y0, y1, pick=pick)
        out.append(_track(md, s[0], s[1], s[2], half, 130, 400))
    out.append(_track(m, s[0], s[1], s[2], half, 130, 20))
    return out


def read(image, at):
    xa, ya, m, half = _calibrate(image)
    path = {}
    for p in _paths(m, xa, ya, half):
        for c, v in p.items():
            if c in path and abs(path[c][0] - v[0]) > 2 * half:
                path[c] = (v[0], None, True)
            elif c not in path or path[c][2]:
                path[c] = v
    good = sorted(c for c, v in path.items() if not v[2] and v[1] is not None)
    mis = max(xa.residual_px, ya.residual_px, 0.5)
    upp = abs(ya.b)

    def slope_at(cs):
        if len(cs) < 5:
            return 0.0
        return float(np.polyfit(cs, [path[q][0] for q in cs], 1)[0])

    out = []
    for x in at:
        col = int(math.floor(xa.to_pixel(float(x))))
        if col in path and (path[col][2] or path[col][1] is None):
            out.append({"x": float(x), "y": None, "note": "another line touches or crosses the curve here"})
            continue
        if col in path:
            centre, hh = path[col][0], path[col][1]
            y = ya.to_value(centre)
            e = (max(hh, half) + mis + 2) * upp
            out.append({"x": float(x), "y": y, "lo": y - e, "hi": y + e, "px": [col, centre],
                        "note": f"on the line; run half-height {hh:.1f} px"})
            continue
        left = [q for q in good if col - 90 <= q < col]
        right = [q for q in good if col < q <= col + 90]
        amb_between = any(path[q][2] or path[q][1] is None for q in path if (left and right and left[-1] < q < right[0]))
        if not left or not right or amb_between:
            out.append({"x": float(x), "y": None, "note": "in a gap of the line with no dash end on one side, or next to a crossing"})
            continue
        cl, cr = left[-1], right[0]
        f = (col - cl) / (cr - cl)
        centre = path[cl][0] + f * (path[cr][0] - path[cl][0])
        kl, kr = slope_at(left[-30:]), slope_at(right[:30])
        dev = 0.5 * min(col - cl, cr - col) * abs(kl - kr)
        y = ya.to_value(centre)
        e = (max(path[cl][1], path[cr][1], half) + mis + 2 + dev) * upp
        out.append({"x": float(x), "y": y, "lo": y - e, "hi": y + e, "px": [col, centre],
                    "note": f"in a dash gap: interpolated between dash ends {cr - cl} px apart"})
    return out
