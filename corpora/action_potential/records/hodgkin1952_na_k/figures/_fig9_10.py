"""Figs. 9 and 10 (p. 16): shared calibration and feature finders.

Both plots have a linear V axis (mV) and a logarithmic ordinate (peak conductance relative to the
value at -100 mV) with labelled decades 1.0, 0.1, 0.01 and 0.001 (the 0.001 decade is the abscissa).

Calibration, from the image only.
  * Abscissa: the darkest row band; ordinate spine: the darkest column band in the left third.
  * x ticks: columns right of the spine that are dark for 6-22 px just above the abscissa band.
    They lie on a regular grid; the right-most regular tick is matched to the right-most printed
    label (0 mV in Fig. 9, +10 mV in Fig. 10), one grid step is 10 mV (the labels go -120, -110, ...).
  * y ticks: rows dark for 8-20 px right of the spine. The longest ones (more than 1.6 times the
    median tick) are the labelled decades, matched top to bottom to 1.0, 0.1, 0.01; the abscissa
    is 0.001. The minor ticks between two decades are matched to log10(2..9) and used in the fit;
    the misfit is the largest residual in px of log10(g) = a*row + b.
Features.
  * Dashed line (the straight asymptote): components at least 2 times taller than wide, 80-210 px
    tall and at most 58 px wide (a dash alone, not merged with a marker), right of the plot middle.
    A straight line col = p*row + q is fitted through the middle column of each of their rows.
  * Markers: holes (white regions enclosed by dark) of 14-48 px on both sides, inside the plot,
    outside the legend box. The hole's shape gives the marker: the fraction of its bounding box it
    fills (square > 0.86; circle 0.68-0.86; triangles and diamond 0.38-0.66), and for the last group
    the hole width in its top and bottom fifths (an upright triangle is wide at the bottom, an
    inverted one at the top, a diamond narrow at both). The marker centre is the hole centroid,
    which for a uniformly stroked marker is the marker's centroid. A hole split by another marker
    or by the dashed line has a shape that fits no class and is left out.
  * Plus signs (Fig. 10, axon 15): pixels where a horizontal and a vertical stroke of 18 px each way
    are dark and the four diagonals at 12-18 px are white.
"""
import numpy as np
from scipy import ndimage as ndi


def group(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def calibrate(image, right_label):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    rows = dark.sum(axis=1)
    cols = dark.sum(axis=0)
    ax = int(np.argmax(rows))
    band = [r for r in range(ax - 15, ax + 16) if rows[r] > 0.5 * rows[ax]]
    ab0, ab1 = min(band), max(band)
    sp = int(np.argmax(cols[: W // 3]))
    sband = [c for c in range(sp - 15, sp + 16) if cols[c] > 0.5 * cols[sp]]
    s0, s1 = min(sband), max(sband)
    # x ticks
    xt = [c for c in range(s1 + 20, W - 2) if dark[ab0 - 22:ab0 - 5, c].all()]
    xg = np.array([float(np.mean(g)) for g in group(xt) if 4 <= len(g) <= 24])
    d = np.diff(xg)
    step = float(np.median(d[d > 60]))
    k = np.round((xg - xg[-1]) / step)
    ok = np.abs(xg - xg[-1] - k * step) < 0.15 * step
    # drop isolated candidates far from the grid
    xp, xk = xg[ok], k[ok]
    xl = right_label + 10.0 * xk
    axx, bxx = np.polyfit(xp, xl, 1)
    misx = float(np.max(np.abs(np.polyval([axx, bxx], xp) - xl)) / abs(axx))
    # y ticks: rows with a dark run of at least 25 px from the spine's right edge (the spine itself
    # is at most about 12 px wider lower down)
    yt, ylen = [], {}
    for r in range(5, ab0 - 4):
        run = 0
        while s1 + 1 + run < W and dark[r, s1 + 1 + run]:
            run += 1
        if run >= 25:
            yt.append(r)
            ylen[r] = run
    groups = [g for g in group(yt) if 4 <= len(g) <= 22]
    yc = np.array([float(np.mean(g)) for g in groups])
    yl = np.array([float(np.median([ylen[r] for r in g])) for g in groups])
    med = float(np.median(yl))
    major = sorted(yc[yl > 1.6 * med])
    minor = yc[yl <= 1.6 * med]
    y0 = 0.5 * (ab0 + ab1)
    # decades from the abscissa (0.001) upward: the long ticks are 0.01, 0.1, (1.0)
    mrows = list(major) + [y0]
    mlog = [-3.0 + (len(mrows) - 1 - i) for i in range(len(mrows))]
    pr, pl = list(mrows), list(mlog)
    for i in range(len(mrows) - 1):
        top, bot = mrows[i], mrows[i + 1]
        mins = sorted(m for m in minor if top + 5 < m < bot - 5)
        if len(mins) == 8:  # 9, 8, ..., 2 times the lower decade, top to bottom
            for m, kk in zip(mins, range(9, 1, -1)):
                pr.append(m)
                pl.append(mlog[i + 1] + np.log10(kk))
    above = sorted((m for m in minor if m < mrows[0] - 5), reverse=True)
    if len(above) == 9:  # 2, 3, ..., 10 times the top long tick, bottom to top
        for m, kk in zip(above, range(2, 11)):
            pr.append(m)
            pl.append(mlog[0] + np.log10(kk))
    ay, by = np.polyfit(pr, pl, 1)
    # the scan stretches the decades unequally (up to about 2 %), so the ordinate is interpolated
    # piecewise linearly between neighbouring matched ticks; its misfit is the largest error in px
    # made by predicting each interior tick from its two neighbours
    o = np.argsort(pr)
    rr, ll = np.array(pr)[o], np.array(pl)[o]
    loo = []
    for i in range(1, len(rr) - 1):
        lp = np.interp(rr[i], [rr[i - 1], rr[i + 1]], [ll[i - 1], ll[i + 1]])
        loo.append(abs(lp - ll[i]) / abs(ay))
    misy = float(max(loo))
    return {"dark": dark, "ab": (ab0, ab1), "spine": (s0, s1), "ax": float(axx), "bx": float(bxx),
            "ay": float(ay), "by": float(by), "rr": rr, "ll": ll, "misx": misx, "misy": misy,
            "nx": len(xp), "ny": len(pr), "nminor": len(pr) - len(mrows)}


def to_x(cal, c):
    return cal["ax"] * c + cal["bx"]


def to_log(cal, r):
    rr, ll = cal["rr"], cal["ll"]
    if rr[0] <= r <= rr[-1]:
        return float(np.interp(r, rr, ll))
    return cal["ay"] * r + cal["by"]


def col_of(cal, x):
    return (x - cal["bx"]) / cal["ax"]


def dashes(cal, min_col):
    dark = cal["dark"]
    lab, n = ndi.label(dark)
    comps = []
    for i, s in enumerate(ndi.find_objects(lab), start=1):
        h = s[0].stop - s[0].start
        w = s[1].stop - s[1].start
        if 60 <= h <= 210 and w <= 64 and h >= 1.8 * w and s[1].start > min_col and s[0].stop < cal["ab"][0] - 3:
            sub = lab[s] == i
            pts = []
            for rr in range(sub.shape[0]):
                cc = np.nonzero(sub[rr])[0]
                if cc.size:
                    pts.append((rr + s[0].start, 0.5 * (cc[0] + cc[-1]) + s[1].start))
            comps.append(np.array(pts))
    # a component off the line (a bracket of the legend, a letter) is dropped, worst first, until
    # every component's median residual is under 8 px
    while True:
        pts = np.vstack(comps)
        p, q = np.polyfit(pts[:, 0], pts[:, 1], 1)
        meds = [float(np.median(np.abs(np.polyval([p, q], c[:, 0]) - c[:, 1]))) for c in comps]
        worst = int(np.argmax(meds))
        if meds[worst] < 8 or len(comps) <= 3:
            break
        comps.pop(worst)
    res = float(np.max(np.abs(np.polyval([p, q], pts[:, 0]) - pts[:, 1])))
    return float(p), float(q), res, len(comps)


def line_at(image, at, right_label, min_frac=0.5):
    """The dashed asymptote read at the requested V: the row where the fitted line crosses that
    column. Interval: the largest residual of the dash middles (in columns), turned into rows by the
    slope, plus the y misfit, plus the slope times the x misfit."""
    cal = calibrate(image, right_label)
    W = cal["dark"].shape[1]
    p, q, res, n = dashes(cal, int(min_frac * W))
    out = []
    for a in at:
        x = float(a)
        c = col_of(cal, x)
        r = (c - q) / p
        dpx = abs(res / p) + cal["misy"] + cal["misx"] / abs(p)
        lg = to_log(cal, r)
        dl = dpx * abs(cal["ay"])
        out.append({"x": x, "y": float(10 ** lg), "lo": float(10 ** (lg - dl)), "hi": float(10 ** (lg + dl)),
                    "px": [float(c), float(r)], "px_lo": float(r + dpx), "px_hi": float(r - dpx),
                    "note": "dashed line: straight fit through %d dash rows (max residual %.1f px); y misfit %.1f px, x misfit %.1f px"
                            % (n, res, cal["misy"], cal["misx"])})
    return out


def _classify(hole):
    h, w = hole.shape
    fill = hole.sum() / float(h * w)
    if not (0.6 <= h / w <= 1.6):
        return None
    lr = (hole & hole[:, ::-1]).sum() / float((hole | hole[:, ::-1]).sum())
    ud = (hole & hole[::-1]).sum() / float((hole | hole[::-1]).sum())
    if fill > 0.86:
        return "square" if 24 <= h <= 36 and 24 <= w <= 36 and abs(h - w) <= 6 else None
    if 0.68 <= fill <= 0.86:
        # a circle's hole is symmetric both ways; a square's hole cut by a neighbour is not
        ok = 27 <= h <= 36 and 27 <= w <= 36 and abs(h - w) <= 4 and lr >= 0.88 and ud >= 0.88
        return "circle" if ok else None
    if not (19 <= h <= 40 and 19 <= w <= 40):
        return None
    # triangles and diamonds are left-right symmetric; a hole cut by a neighbouring marker is not
    if lr < 0.75:
        return None
    if 0.38 <= fill <= 0.66:
        k = max(1, h // 5)
        top = hole[:k].sum(axis=1).mean() / w
        bot = hole[-k:].sum(axis=1).mean() / w
        mid = hole[h // 2 - k // 2:h // 2 + k // 2 + 1].sum(axis=1).mean() / w
        # a triangle's hole is about half as wide at mid-height; a square's hole cut by a
        # neighbouring marker stays nearly full width there
        if bot > 0.55 and top < 0.3 and 0.3 < mid < 0.75:
            return "triangle_up"
        if top > 0.55 and bot < 0.3 and 0.3 < mid < 0.75:
            return "triangle_down"
        if mid > 0.6 and top < 0.35 and bot < 0.35 and ud >= 0.75:
            return "diamond"
    return None


def holes(cal, legend):
    dark = cal["dark"]
    filled = ndi.binary_fill_holes(dark) & ~dark
    lab, n = ndi.label(filled)
    out = []
    s1 = cal["spine"][1]
    ab0 = cal["ab"][0]
    for i, s in enumerate(ndi.find_objects(lab), start=1):
        h = s[0].stop - s[0].start
        w = s[1].stop - s[1].start
        if not (14 <= h <= 48 and 14 <= w <= 48):
            continue
        rr, cc = np.nonzero(lab[s] == i)
        r = float(rr.mean() + s[0].start)
        c = float(cc.mean() + s[1].start)
        if c < s1 + 10 or r > ab0 - 5:
            continue
        if legend[0] <= c <= legend[2] and legend[1] <= r <= legend[3]:
            continue
        kind = _classify(lab[s] == i)
        out.append((kind, c, r, h, w))
    return out


def pluses(cal, legend, arm=18):
    dark = cal["dark"].astype(float)
    H, W = dark.shape
    pad = arm + 3
    p = np.pad(dark, pad)

    def sh(dr, dc):
        return p[pad + dr:pad + dr + H, pad + dc:pad + dc + W]

    ok = cal["dark"].copy()
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        acc = np.zeros_like(dark)
        for k in range(1, arm + 1):
            acc += sh(dr * k, dc * k)
        ok &= acc / arm >= 0.9
    for dr, dc in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
        acc = np.zeros_like(dark)
        for k in range(12, 19):
            acc += sh(dr * k, dc * k)
        ok &= acc / 7 <= 0.15
    # a plus's arms end about 30 px from its centre: at least three of the four directions are
    # white at 32-38 px (the edge of a square or a dash crossing it runs on)
    p2 = np.pad(dark, 40)
    ends = np.zeros_like(dark)
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        acc = np.zeros_like(dark)
        for k in range(32, 39):
            acc += p2[40 + dr * k:40 + dr * k + H, 40 + dc * k:40 + dc * k + W]
        ends += (acc / 7 < 0.3)
    ok &= ends >= 3
    ok[:, :cal["spine"][1] + 30] = False
    ok[cal["ab"][0] - 25:, :] = False
    lab, n = ndi.label(ndi.binary_dilation(ok, iterations=3))
    out = []
    for i, s in enumerate(ndi.find_objects(lab), start=1):
        rr, cc = np.nonzero((lab[s] == i) & ok[s])
        c, r = float(cc.mean() + s[1].start), float(rr.mean() + s[0].start)
        if legend[0] <= c <= legend[2] and legend[1] <= r <= legend[3]:
            continue
        if all(np.hypot(c - q[1], r - q[2]) > 30 for q in out):
            out.append(("plus", c, r, int(rr.size), 0))
    return out


def markers(image, kind, right_label, legend, ring=6.0):
    """All markers of one kind, as points (x read from the centre column)."""
    cal = calibrate(image, right_label)
    found = pluses(cal, legend) if kind == "plus" else [q for q in holes(cal, legend) if q[0] == kind]
    out = []
    for _, c, r, h, w in sorted(found, key=lambda q: q[1]):
        x = to_x(cal, c)
        lg = to_log(cal, r)
        dpx = ring + cal["misy"]
        dl = dpx * abs(cal["ay"])
        out.append({"x": round(float(x), 1), "y": float(10 ** lg), "lo": float(10 ** (lg - dl)),
                    "hi": float(10 ** (lg + dl)), "px": [c, r], "px_lo": r + dpx, "px_hi": r - dpx,
                    "note": "%s centre; interval %.0f px centring + %.1f px y misfit (%d minor ticks in the fit)"
                            % (kind, ring, cal["misy"], cal["nminor"])})
    return out
