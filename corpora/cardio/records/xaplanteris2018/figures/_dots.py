"""Shared reading code for the scatter plots of xaplanteris2018: Fig. 3 (PDF p. 5, second against first
measurement) and Fig. 4 (PDF p. 6, Bland-Altman difference against average). One small filled black dot
per artery (129 arteries per panel).

The panels are low-resolution raster images in the PDF (about 200 dpi: the 1200-dpi rendering is made of
blocks of 6 x 6 px), so one native pixel is 6 px here. Everything below comes from the image; the only
numbers typed in are the printed tick labels, passed in by each reading.

Calibration (calibrate)
  y axis    the column with the longest continuous vertical run of ink (gray < 200: the axes are gray)
            in the left half.
  x axis    the row with the longest continuous horizontal run right of the y axis (the bottom axis in
            Fig. 3; the solid zero line in Fig. 4).
  y ticks   rows where a short run sticks out left of the y axis, in thin groups; the evenly spaced set
            matching the printed labels with the most ink (_pick). The dotted limit lines of Fig. 4 also
            start just left of the axis; they are not evenly spaced with the ticks.
  x ticks   'plain': columns where a short run hangs below the axis (Fig. 3; Fig. 4 R and Pd/Pa).
            'faint': Fig. 4 Ti and Q, where the dotted bias line lies under the zero line and the ticks
            stick out one native pixel below it, faint: the first rows below the dotted line.
            'dark': Fig. 4 T, where the ticks are no longer than the dashes and only darken the dash
            they overlap (gray < 70); only the two end ticks (-2.0, 0.0) are clear of dots.
            Straight-line fit; the largest misfit (pixels) is reported and added to every interval.
Dots
  black_dots (Fig. 4): every dot has a black core (gray < 60) of 2-3 native pixels, 12-18 px; lines are
  one native pixel wide. An opening with a 9 x 9 square keeps cores (and text strokes) and drops lines;
  text is masked (text_zone). Each core, with its gray fringe within 8 px, is a part; a part holds
  n = round(darkness / darkness of one dot) dots (the darkness of a dot does not depend on how it falls
  on the native pixel grid; its core area does), split by k-means when n > 1.
  isolated_dots (Fig. 3): the regression line and confidence curves are black and as thick as a dot, so
  only dots clear of every line, text and other dot are read.
Intervals (95%)
  a single dot: centre +- (1 native pixel + the calibration misfit); a dot split from a fused group:
  +- (the dot diameter + the misfit), since its place inside the group is a guess.
Limitations
  dots drawn on top of each other (identical values) count once; a fused group's count is estimated from
  its darkness; dots on the tick labels or 'Average' are masked with the text.
"""

import numpy as np
from scipy import ndimage
from scipy.cluster.vq import kmeans2

from boxgraph.digitize import regular_ticks


def _pick(run, ink, n, min_step=150.0, tol=10.0, maxw=20):
    """The n labelled ticks of an axis. `run` is, per row or column, the length of the ink run sticking
    out of the axis line; `ink` the summed darkness of a band 30 px deep outside the line. Candidates
    are thin groups (at most 20 px across) with runs 12-80 px. In Fig. 4 the dashes of the dotted bias
    line lie just under the x axis and hang almost as far as the ticks; a tick is darker there, where
    it overlaps a dash. So the ticks are taken as the evenly spaced set of n candidates (first to last,
    every one within `tol` px of its place, spacing at least `min_step` px) with the most ink."""
    big = (run >= 8) & (run <= 200)
    groups = [gg for gg in _groups(np.flatnonzero(big)) if len(gg) <= maxw]
    if not groups:
        return []
    pos = np.array([float(np.mean(gg)) + 0.5 for gg in groups])
    # each candidate is placed at its darkest column/row, and scored by it
    best_at = np.array([float(np.mean([c for c in gg if ink[c] >= 0.9 * ink[gg].max()])) + 0.5
                        for gg in groups])
    score = np.array([float(ink[gg].max()) for gg in groups])
    best = None
    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            step = (pos[j] - pos[i]) / (n - 1)
            if step < min_step:
                continue
            sel = []
            for k in range(n):
                want = pos[i] + k * step
                m = int(np.argmin(np.abs(pos - want)))
                if abs(pos[m] - want) > tol:
                    break
                sel.append(m)
            else:
                s = float(score[sel].sum())
                if best is None or s > best[0]:
                    best = (s, sel)
    if best is None:
        return list(pos)
    return [float(best_at[m]) for m in best[1]]


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _longest_run(v):
    best, start, cur, cs = 0, 0, 0, 0
    for i, x in enumerate(v):
        if x:
            if cur == 0:
                cs = i
            cur += 1
            if cur > best:
                best, start = cur, cs
        else:
            cur = 0
    return best, start


def _fit(pos, labels, what):
    pos = sorted(pos)
    if len(pos) > len(labels):
        pos = sorted(regular_ticks(pos, tol=8.0, min_gap=40.0))
    if len(pos) != len(labels):
        raise ValueError(f"{what}: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    p = np.array(pos, float)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis, pos


def calibrate(image, xlabels, ylabels, xmode="plain", x_min_step=150.0):
    """xmode 'plain' (Fig. 3, and Fig. 4 R and Pd/Pa: ticks hang below the axis line further than
    anything else thin), 'faint' (Fig. 4 Ti and Q: ticks stick out one native pixel below the dotted
    bias line under the zero line), 'dark' (Fig. 4 T: ticks only darken the dashes they overlap)."""
    img = image[..., :3].astype(float)
    g = img.mean(axis=2)
    dots_ink = g < 128
    d = g < 200  # axes and ticks are drawn in gray
    H, W = d.shape
    # y axis: longest vertical run in the left half
    runs = [_longest_run(d[:, c]) for c in range(W // 2)]
    lens = np.array([r[0] for r in runs])
    cols = np.flatnonzero(lens >= 0.95 * lens.max())
    grp = _groups(cols)[0]
    yc0, yc1 = grp[0], grp[-1]
    y_top = runs[grp[0]][1]
    y_bot = y_top + lens[grp[0]]
    # x axis: longest horizontal run right of the y axis
    hr = [_longest_run(d[r, yc1 + 1:]) for r in range(H)]
    hl = np.array([h[0] for h in hr])
    rows = np.flatnonzero(hl >= 0.95 * hl.max())
    xg = _groups(rows)[-1]
    xr0, xr1 = xg[0], xg[-1]
    x_left = yc1 + 1 + hr[xg[0]][1]
    x_right = x_left + hl[xg[0]]
    # y ticks: runs left of the y axis
    left = np.zeros(H, int)
    for r in range(y_top, min(y_bot + 1, H)):
        n = 0
        c = yc0 - 1
        while c >= 0 and d[r, c]:
            n += 1
            c -= 1
        left[r] = n
    dark = 255.0 - g
    yt = _pick(left, dark[:, max(yc0 - 30, 0): yc0].sum(axis=1), len(ylabels))
    # x ticks. In Fig. 4 a dotted line (the bias) lies just under the x axis line and the ticks stick
    # out below it by only one native pixel, drawn faint. So: skip down past every row where ink
    # (gray < 235) covers more than 10% of the axis width; in the 8 rows after that, the columns with
    # faint ink in at least 2 rows, in thin groups (at most 14 px), away from dots, are the candidates.
    if xmode == "plain":
        below = np.zeros(W, int)
        for c in range(yc0, min(x_right + 8, W)):
            n = 0
            r = xr1 + 1
            while r < H and d[r, c]:
                n += 1
                r += 1
            below[c] = n
        xt = _pick(below, dark[xr1 + 1: xr1 + 31, :].sum(axis=0), len(xlabels))
    elif xmode == "dark":
        # Fig. 4 T: the ticks are no longer than the dashes of the dotted bias line they overlap, only
        # darker there (gray under 70 where tick and dash overlap; a dash alone is 100-130)
        r0, r1 = xr0, xr1 + 25
        cores = ndimage.distance_transform_edt(dots_ink) >= 8.5
        near_dot = ndimage.binary_dilation(cores[max(r0 - 15, 0): r1 + 15].any(axis=0), iterations=12)
        n_dark = (g[r0:r1] < 70).sum(axis=0)
        below = np.where((n_dark >= 2) & ~near_dot, 20, 0)
        below[: yc1 + 1] = 0
        below[min(x_right + 8, W):] = 0
        xt = _pick(below, n_dark.astype(float), len(xlabels), maxw=14, min_step=x_min_step)
    else:
        faint = g < 235
        c_lo, c_hi = yc1 + 1, min(x_right + 8, W)
        r = xr1 + 1
        while r < H - 8 and faint[r, c_lo:c_hi].mean() > 0.10:
            r += 1
        band = faint[r: r + 8]
        cores = ndimage.distance_transform_edt(dots_ink) >= 8.5
        near_dot = ndimage.binary_dilation(cores[max(r - 12, 0): r + 20].any(axis=0), iterations=12)
        below = np.where((band.sum(axis=0) >= 2) & ~near_dot, 20, 0)
        below[:c_lo] = 0
        below[c_hi:] = 0
        xt = _pick(below, dark[r: r + 8, :].sum(axis=0), len(xlabels), maxw=14)
    xa, xb, xm, xt = _fit(xt, xlabels, "x axis")
    ya, yb, ym, yt = _fit_y(yt, ylabels)
    cal = {"img": img, "d": dots_ink, "axes": d, "x": (xa, xb, xm), "y": (ya, yb, ym), "xticks": xt, "yticks": yt,
           "box": (yc1 + 1, y_top, x_right, y_bot), "xaxis": (xr0, xr1), "yaxis": (yc0, yc1)}
    return cal


def _fit_y(pos, labels):
    pos = sorted(pos)
    if len(pos) > len(labels):
        pos = sorted(regular_ticks(pos, tol=8.0, min_gap=40.0))
    if len(pos) != len(labels):
        raise ValueError(f"y axis: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    # labels bottom to top; rows top to bottom
    p = np.array(pos, float)
    v = np.array(sorted(labels, reverse=True), float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis, pos


def text_zone(cal):
    """Where text lies inside the plot (the legend of Fig. 3, the tick labels and 'Average' of Fig. 4):
    ink parts (gray < 128) 50-95 px tall and at most 600 px wide (blurred digits merge) that have another such part with its
    top within 8 px and at most 60 px away sideways are glyphs of one text line; each line's bounding
    box, widened by 20 px, is the zone. Its decimal points, commas and the '=' sign fall inside it."""
    g = cal["img"].mean(axis=2)
    ink = g < 128
    lab, n = ndimage.label(ink)
    boxes = []
    for sl in ndimage.find_objects(lab):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if 50 <= h <= 95 and w <= 600:
            boxes.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop))
    zone = np.zeros_like(ink)
    used = set()
    for i, a in enumerate(boxes):
        line = [a]
        for j, b in enumerate(boxes):
            if j != i and abs(a[0] - b[0]) <= 8 and (b[2] - a[3] <= 60 and a[2] - b[3] <= 60):
                line.append(b)
        if len(line) > 1:
            used.add(i)
            r0 = min(b[0] for b in line) - 20
            r1 = max(b[1] for b in line) + 20
            c0 = min(b[2] for b in line) - 20
            c1 = max(b[3] for b in line) + 20
            zone[max(r0, 0): r1, max(c0, 0): c1] = True
    # join pieces of one line across word gaps (where a comma sits)
    return ndimage.binary_closing(zone, structure=np.ones((1, 121), bool))


def black_dots(cal):
    """Dots by their black cores. Each dot is drawn as a block of about 2 x 2 native pixels of black
    (gray < 20, about 12 x 12 px here) in a gray fringe; lines (regression, axes, dashes) are one
    native pixel wide. An opening of the black mask with a 9 x 9 square keeps dot cores and text
    strokes and drops lines. Parts centred in the text zone are dropped. A part of area A holds
    n = round(A / a1) dots, a1 the median area of parts of 80-250 px (single dots); n > 1 parts are
    split by k-means on their pixels."""
    g = cal["img"].mean(axis=2)
    H, W = g.shape
    x0, y0, x1, y1 = cal["box"]
    black = g < 60
    inside = np.zeros((H, W), bool)
    inside[max(y0 - 15, 0): y1 + 1, x0 + 2: min(x1 + 15, W)] = True
    core = ndimage.binary_opening(black & inside, structure=np.ones((9, 9), bool))
    zone = text_zone(cal)
    # the dot with its gray fringe: within 8 px of a core, gray < 230
    region = ndimage.binary_dilation(core, iterations=8) & (g < 230) & inside
    lab, n = ndimage.label(region)
    if n == 0:
        return [], 0.0
    idx = np.arange(1, n + 1)
    D = (255.0 - g) / 255.0
    mass = ndimage.sum(D, lab, idx)
    sls = ndimage.find_objects(lab)
    # a single dot: a part whose core is one compact block (at most 20 x 20 px, 3 x 3 native pixels)
    clab, _ = ndimage.label(core)
    singles = []
    for i, sl in zip(idx, sls):
        cs = np.unique(clab[sl][(lab[sl] == i) & core[sl]])
        if len(cs) == 1:
            rr, cc = np.nonzero(clab[sl] == cs[0])
            if np.ptp(rr) < 20 and np.ptp(cc) < 20:
                singles.append(mass[i - 1])
    m1 = float(np.median(singles)) if singles else float(np.median(mass))
    diam = 2.0 * np.sqrt(m1 / np.pi)  # the diameter of a black disk of the same darkness
    out = []
    for i, sl in zip(idx, sls):
        sub = (lab[sl] == i)
        w = D[sl] * sub
        rr, cc = np.mgrid[sl[0].start:sl[0].stop, sl[1].start:sl[1].stop]
        cr, cc0 = float((w * rr).sum() / w.sum()), float((w * cc).sum() / w.sum())
        if zone[int(cr), int(cc0)]:
            continue
        k = max(1, int(round(mass[i - 1] / m1)))
        if k == 1:
            out.append((cr + 0.5, cc0 + 0.5, 1))
            continue
        # split: k-means on the dark pixels, each repeated by its darkness in quarters
        sel = (w > 0.5)
        pts = np.column_stack([rr[sel], cc[sel]]).astype(float)
        if len(pts) < k:
            pts = np.column_stack([rr[sub], cc[sub]]).astype(float)
        rng = np.random.default_rng(0)
        init = pts[rng.choice(len(pts), k, replace=False)]
        cent, _ = kmeans2(pts, init, minit="matrix", iter=50)
        for r, c in cent:
            out.append((float(r) + 0.5, float(c) + 0.5, k))
    return out, diam


def isolated_dots(cal):
    """Fig. 3 only: the regression line and its two dashed confidence curves are drawn in black about
    2 native pixels wide, as thick as a dot, so dots on or touching them cannot be told from them.
    Only isolated dots are read: a black core (as in black_dots) that is one compact block (under
    20 px each way) with the darkness of one dot (0.6-1.4 of the median), whose surrounding ring
    (16-26 px from its centre) holds almost no ink (under 4% of gray < 128): a dot clear of lines,
    text and other dots."""
    g = cal["img"].mean(axis=2)
    H, W = g.shape
    x0, y0, x1, y1 = cal["box"]
    inside = np.zeros((H, W), bool)
    inside[max(y0 - 15, 0): y1 + 1, x0 + 2: min(x1 + 15, W)] = True
    core = ndimage.binary_opening((g < 60) & inside, structure=np.ones((9, 9), bool))
    clab, n = ndimage.label(core)
    if n == 0:
        return [], 0.0
    D = (255.0 - g) / 255.0
    ink = g < 128
    R = 26
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    rr = np.hypot(yy, xx)
    ring = (rr >= 16) & (rr <= R)
    cand = []
    for i, sl in enumerate(ndimage.find_objects(clab), start=1):
        if sl[0].stop - sl[0].start >= 20 or sl[1].stop - sl[1].start >= 20:
            continue
        cr = 0.5 * (sl[0].start + sl[0].stop)
        cc = 0.5 * (sl[1].start + sl[1].stop)
        r, c = int(cr), int(cc)
        if r - R < 0 or c - R < 0 or r + R + 1 > H or c + R + 1 > W:
            continue
        if ink[r - R: r + R + 1, c - R: c + R + 1][ring].mean() >= 0.04:
            continue
        win = D[r - 15: r + 16, c - 15: c + 16]
        ys, xs = np.mgrid[r - 15: r + 16, c - 15: c + 16]
        m = float(win.sum())
        cand.append(((win * ys).sum() / m + 0.5, (win * xs).sum() / m + 0.5, m))
    if not cand:
        return [], 0.0
    m1 = float(np.median([c[2] for c in cand]))
    zone = text_zone(cal)
    out = [(r, c, 1) for r, c, m in cand if 0.6 * m1 <= m <= 1.4 * m1 and not zone[int(r), int(c)]]
    return out, 2.0 * np.sqrt(m1 / np.pi)


def to_readings(cal, pts, diam, native=6.0):
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    res = []
    for row, col, k in pts:
        half = native if k == 1 else diam
        hy, hx = half + ym, half + xm
        x = xa + xb * col
        y = ya + yb * row
        ylo, yhi = sorted([ya + yb * (row + hy), ya + yb * (row - hy)])
        note = "single dot" if k == 1 else f"one of {k} fused dots, placed by k-means"
        res.append({"x": float(x), "y": float(y), "lo": float(ylo), "hi": float(yhi),
                    "px": [float(col), float(row)], "px_lo": float(row - hy), "px_hi": float(row + hy),
                    "note": f"{note}; x +-{abs(xb) * hx:.3g}; dot {diam:.0f} px across; "
                            f"misfit x {xm:.1f} px, y {ym:.1f} px"})
    res.sort(key=lambda p: (p["x"], p["y"]))
    return res


def read_scatter(image, xlabels, ylabels):
    """Fig. 3: the isolated dots only (see isolated_dots)."""
    cal = calibrate(image, xlabels, ylabels, xmode="plain")
    pts, diam = isolated_dots(cal)
    return to_readings(cal, pts, diam)


def read_bland_altman(image, xlabels, ylabels, xmode, x_min_step=150.0):
    """Fig. 4: every dot (see black_dots)."""
    cal = calibrate(image, xlabels, ylabels, xmode=xmode, x_min_step=x_min_step)
    pts, diam = black_dots(cal)
    res = to_readings(cal, pts, diam)
    if len(xlabels) == 2:
        for r in res:
            r["note"] += "; x calibrated on two ticks only (the others hide under the dotted line)"
    return res


def read_limit_line(image, xlabels, ylabels, xmode, which, at, x_min_step=150.0):
    """Fig. 4: a dotted limit-of-agreement line ('upper' or 'lower'), read at each x in `at`. The line
    is horizontal, so every position gives the same row; the interval is half the dash height (half a
    native pixel, 3 px) + 1 px + the y misfit."""
    cal = calibrate(image, xlabels, ylabels, xmode=xmode, x_min_step=x_min_step)
    row, frac = hline(cal, at, which)
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    half = 4.0 + ym
    y = ya + yb * row
    lo, hi = sorted([ya + yb * (row + half), ya + yb * (row - half)])
    res = []
    for x in at:
        col = (float(x) - xa) / xb
        res.append({"x": float(x), "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(col), float(row)], "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"dotted {which} line at row {row:.1f} (dashes on {100 * frac:.0f}% of the plot width); "
                            f"misfit y {ym:.1f} px"})
    return res


def hline(cal, at, which):
    """Read a dotted horizontal line (Bland-Altman limit) at each x in `at`: the row, above
    ('upper') or below ('lower') the x axis line, with the most ink over the plot width when only
    pixels outside dots count (dots are removed by the opening above)."""
    d = cal["d"]
    H, W = d.shape
    x0, y0, x1, y1 = cal["box"]
    xr0, xr1 = cal["xaxis"]
    dt = ndimage.distance_transform_edt(d)
    yy, xx = np.mgrid[-10:11, -10:11]
    disk = np.hypot(yy, xx) <= 9.5
    dotink = ndimage.binary_dilation(dt >= 8.5, structure=disk, iterations=1)
    thin = cal["axes"] & ~ndimage.binary_dilation(dotink, iterations=2)
    prof = thin[:, x0 + 40: x1 - 10].sum(axis=1).astype(float)
    if which == "upper":
        rng = range(y0 + 5, xr0 - 20)
    else:
        rng = range(xr1 + 20, y1 - 5)
    rows = np.array(list(rng))
    pr = prof[rows]
    top = rows[np.argmax(pr)]
    # the line is a few px thick: centroid of the rows above half the peak, within 12 px
    win = [r for r in range(top - 12, top + 13) if prof[r] >= 0.5 * prof[top]]
    row = float(np.average(win, weights=prof[win])) + 0.5
    # dashes: confirm periodic ink along the row (fraction of columns with ink)
    frac = float(prof[top]) / max(1, (x1 - 10) - (x0 + 40))
    return row, frac
