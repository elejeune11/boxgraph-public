"""Fig. 13 (p. 21): shared calibration and feature finders for the three panels (a, b, c).

Calibration, from the image only. The abscissa is the darkest row (a line about 12 px thick at
900 dpi); the ordinate is the darkest column in the right third (the spine, about 12 px thick).
x ticks are columns left of the spine that are dark both 4-11 px above and 5-12 px below the
abscissa band (the ticks cross the axis). They lie on a regular 10 mV grid; the labels printed under
them (-120, -100, -60, -40, -20 in a; -80, -60, -40, -20 in b and c) put -20 mV under the second tick
left of the spine, so the tick next to the spine is -10 mV and each step left is -10 mV. y ticks are
rows dark across 8-16 px left of the spine band; they lie on a regular grid of 0.1 mA/cm2 (labels
1.0, 0.5, -0.5, -1.0 at every fifth tick), with 0 at the middle of the abscissa band, counted upward.
Each axis is a least-squares line through its ticks; the misfit is the largest residual in pixels.

Circles: the white holes enclosed by small rings (holes split by a crossing line are merged); a
circle's merged hole is 15-30 px and nearly square, which leaves out the elongated holes of the
digits 0, 6, 8 and the letters A, B, a, b.
Crosses: pixels from which all four half-diagonals of 14 px are at least 85 % dark (the two strokes
of an x); a sloping curve fills at most two of them. Each connected group gives one cross centre.
Curves: traced column by column from a seed (the dark run nearest a rough point given in mV and
mA/cm2, which only says which curve is meant), following the run nearest the slope-extrapolated row; a run longer than the line would be at
that slope is flagged as merged (a marker, a letter or the other curve on it).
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


def _regular(cands, step_guess):
    c = np.array(sorted(cands), float)
    d = np.diff(c)
    step = float(np.median(d[(d > 0.7 * step_guess) & (d < 1.3 * step_guess)]))
    k = np.round((c - c[-1]) / step)
    a, b = np.polyfit(k, c, 1)
    ok = np.abs(np.polyval([a, b], k) - c) < 0.15 * step
    return c[ok], k[ok]


def calibrate(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    rows = dark.sum(axis=1)
    cols = dark.sum(axis=0)
    ax = int(np.argmax(rows))
    band = [r for r in range(ax - 15, ax + 16) if rows[r] > 0.5 * rows[ax]]
    ab0, ab1 = min(band), max(band)
    sp = int(np.argmax(cols[int(0.7 * W):])) + int(0.7 * W)
    sband = [c for c in range(sp - 15, sp + 16) if cols[c] > 0.5 * cols[sp]]
    s0, s1 = min(sband), max(sband)
    # x ticks
    xt = [c for c in range(5, s0 - 10)
          if dark[ab0 - 11:ab0 - 4, c].all() and dark[ab1 + 5:ab1 + 12, c].all()]
    xg = [float(np.mean(g)) for g in group(xt) if 3 <= len(g) <= 20]
    cal_dbg = {"xg": xg}
    xp, xk = _regular(xg, 100.0)
    # the last regular tick must be one step from the spine (the -10 mV tick)
    step = float(np.polyfit(xk, xp, 1)[0])
    kk = xk - xk.max() - 1  # -1 for the tick next to the spine
    xl = 10.0 * kk
    ax_, bx_ = np.polyfit(xp, xl, 1)
    misx = float(np.max(np.abs(np.polyval([ax_, bx_], xp) - xl)) / abs(ax_))
    # y ticks
    yt = [r for r in range(5, H - 5) if not (ab0 - 3 <= r <= ab1 + 3) and dark[r, s0 - 16:s0 - 7].all()]
    yg = [float(np.mean(g)) for g in group(yt) if 3 <= len(g) <= 20]
    y0 = 0.5 * (ab0 + ab1)
    yg = np.array(sorted(yg + [y0]))
    d = np.diff(yg)
    ystep = float(np.median(d[(d > 60) & (d < 160)]))
    k = np.round((yg - y0) / -ystep)
    ok = np.abs(yg - y0 + k * ystep) < 0.15 * ystep
    py, ly = yg[ok], 0.1 * k[ok]
    ay_, by_ = np.polyfit(py, ly, 1)
    misy = float(np.max(np.abs(np.polyval([ay_, by_], py) - ly)) / abs(ay_))
    return {"dark": dark, "ab": (ab0, ab1), "spine": (s0, s1), "ax": float(ax_), "bx": float(bx_),
            "ay": float(ay_), "by": float(by_), "misx": misx, "misy": misy, "nx": len(xp), "ny": len(py),
            "xstep": step, "ystep": ystep}


def to_x(cal, c):
    return cal["ax"] * c + cal["bx"]


def to_y(cal, r):
    return cal["ay"] * r + cal["by"]


def col_of(cal, x):
    return (x - cal["bx"]) / cal["ax"]


def digit_boxes(cal):
    """Boxes of the tick-label digits printed under the abscissa: connected dark pieces lying wholly
    in the 15-130 px band below it, 40-80 px tall and 20-65 px wide."""
    dark = cal["dark"]
    ab1 = cal["ab"][1]
    r0, r1 = ab1 + 15, ab1 + 130
    band = dark[r0:r1, :cal["spine"][0] - 5]
    lab, n = ndi.label(band)
    out = []
    for s in ndi.find_objects(lab):
        h = s[0].stop - s[0].start
        w = s[1].stop - s[1].start
        # digits are taller than wide; a cross (an x of two strokes) is about square
        if s[0].start > 0 and s[0].stop < r1 - r0 and 40 <= h <= 80 and 20 <= w <= 65 and h > 1.15 * w:
            out.append((s[1].start - 3, s[0].start + r0 - 3, s[1].stop + 3, s[0].stop + r0 + 3))
    return out


def in_digit(boxes, c, r):
    return any(b[0] <= c <= b[2] and b[1] <= r <= b[3] for b in boxes)


def circles(cal):
    dark = cal["dark"]
    boxes = digit_boxes(cal)
    holes = ndi.binary_fill_holes(dark) & ~dark
    lab, n = ndi.label(holes)
    comps = []
    for s in ndi.find_objects(lab):
        h = s[0].stop - s[0].start
        w = s[1].stop - s[1].start
        if 3 <= h <= 32 and 3 <= w <= 32 and s[1].stop < cal["spine"][0] - 5:
            comps.append([s[0].start, s[0].stop - 1, s[1].start, s[1].stop - 1])
    merged = []
    for q in sorted(comps, key=lambda z: (z[2], z[0])):
        for m in merged:
            if max(m[1], q[1]) - min(m[0], q[0]) <= 30 and max(m[3], q[3]) - min(m[2], q[2]) <= 30:
                m[:] = [min(m[0], q[0]), max(m[1], q[1]), min(m[2], q[2]), max(m[3], q[3])]
                break
        else:
            merged.append(list(q))
    out = []
    for r0, r1, c0, c1 in merged:
        h, w = r1 - r0 + 1, c1 - c0 + 1
        c, r = (c0 + c1) / 2.0, (r0 + r1) / 2.0
        if not (15 <= h <= 30 and 15 <= w <= 30 and abs(h - w) <= 6) or in_digit(boxes, c, r):
            continue
        # a second hole close by that was not merged in: the letter B
        if any(not (r0 <= (q[0] + q[1]) / 2 <= r1 and c0 <= (q[2] + q[3]) / 2 <= c1)
               and abs((q[0] + q[1]) / 2 - r) < 40 and abs((q[2] + q[3]) / 2 - c) < 20 for q in comps):
            continue
        out.append((c, r, w, h))
    return out


def crosses(cal, L=18, frac=0.7, gap=(12, 18)):
    dark = cal["dark"].astype(float)
    H, W = dark.shape
    pad = max(L, gap[1]) + 3
    p = np.pad(dark, pad)

    def shifted(dr, dc):
        return p[pad + dr:pad + dr + H, pad + dc:pad + dc + W]

    arms = []
    for dr, dc in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
        acc = np.zeros_like(dark)
        for k in range(1, L + 1):
            acc += shifted(dr * k, dc * k)
        arms.append(acc / L)
    resp = np.minimum.reduce(arms) >= frac
    resp &= cal["dark"]
    resp[:, cal["spine"][0] - 20:] = False
    # between the arms of an x the four axis directions are white; a curve through the cross darkens
    # at most one opposite pair; rings (circles, the digit 0) and axis-tick crossings darken both
    orth = []
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        acc = np.zeros_like(dark)
        for k in range(gap[0], gap[1] + 1):
            acc += shifted(dr * k, dc * k)
        orth.append(acc / (gap[1] - gap[0] + 1) < 0.3)
    resp &= (orth[0] & orth[1]) | (orth[2] & orth[3])
    lab, n = ndi.label(ndi.binary_dilation(resp, iterations=3))
    boxes = digit_boxes(cal)
    out = []
    for i, s in enumerate(ndi.find_objects(lab), start=1):
        rr, cc = np.nonzero((lab[s] == i) & resp[s])
        c, r = float(cc.mean() + s[1].start), float(rr.mean() + s[0].start)
        if rr.size >= 15 and not in_digit(boxes, c, r):
            out.append((c, r, int(rr.size)))
    # two responses closer than one arm are the same cross (a curve through its centre splits it)
    merged = []
    for c, r, n in sorted(out, key=lambda q: -q[2]):
        if all(np.hypot(c - m[0], r - m[1]) > L for m in merged):
            merged.append((c, r, n))
    return merged


def runs_in(dark, c, r_lo, r_hi):
    col = dark[r_lo:r_hi, c]
    return [(g[0] + r_lo, g[-1] + r_lo) for g in group(list(np.nonzero(col)[0]))]


def trace(cal, seed_x, seed_y, direction, max_gap=90, stop_x=None):
    """Trace one curve from the run nearest (seed_x, seed_y) (in mV and mA/cm2), moving left (-1) or
    right (+1). Returns {col: (row, run_length, clean)}; the abscissa band is blanked first."""
    dark = cal["dark"].copy()
    ab0, ab1 = cal["ab"]
    dark[ab0 - 1:ab1 + 2, :] = False
    H = dark.shape[0]
    c = int(round(col_of(cal, seed_x)))
    r_seed = (seed_y - cal["by"]) / cal["ay"]
    rr = [q for q in runs_in(dark, c, 0, H) if q[1] - q[0] >= 3]
    a, b = min(rr, key=lambda q: abs(0.5 * (q[0] + q[1]) - r_seed))
    c0 = c
    # local slope and line thickness at the seed, from the runs nearest the seed row in nearby columns
    seedpts = []
    for cc in range(c0 - 6, c0 + 7):
        rs = runs_in(dark, cc, 0, H)
        if rs:
            q = min(rs, key=lambda q: abs(0.5 * (q[0] + q[1]) - 0.5 * (a + b)))
            seedpts.append((cc, 0.5 * (q[0] + q[1]), q[1] - q[0] + 1))
    sl0 = np.polyfit([q[0] for q in seedpts], [q[1] for q in seedpts], 1)[0] if len(seedpts) >= 5 else 0.0
    thick = float(np.median([q[2] for q in seedpts])) / np.sqrt(1 + sl0 * sl0)
    pts = {c: (0.5 * (a + b), b - a + 1, True)}
    hist = [(c, 0.5 * (a + b))]   # clean points only
    gap = 0
    s0 = cal["spine"][0]
    stop_c = None if stop_x is None else col_of(cal, stop_x)
    while True:
        c += direction
        if c < 2 or c > s0 - 25:
            break
        if stop_c is not None and (c - stop_c) * direction > 0:
            break
        recent = [q for q in hist[-25:] if abs(q[0] - c) <= 80]
        if len(recent) >= 15 and abs(recent[-1][0] - recent[0][0]) >= 20:
            k = np.polyfit([q[0] - c for q in recent], [q[1] for q in recent], 2)
            pred, sl = float(k[2]), float(k[1])
            pl = hist[-1][1] + sl * (c - hist[-1][0])
            if abs(pred - pl) > 0.5 * abs(c - hist[-1][0]) + 3:  # a wild quadratic: fall back to the line
                pred = pl
        elif len(recent) >= 6:
            sl = np.polyfit([q[0] for q in recent], [q[1] for q in recent], 1)[0]
            pred = hist[-1][1] + sl * (c - hist[-1][0])
        else:
            sl = sl0
            pred = hist[-1][1] + sl * (c - hist[-1][0])
        exp_len = thick * np.sqrt(1 + sl * sl)
        cand = [q for q in runs_in(dark, c, 0, H) if q[1] - q[0] >= 1]
        best = None
        tol = 4 + 0.5 * exp_len + 0.1 * gap * (1 + abs(sl))
        for q in cand:
            mid = 0.5 * (q[0] + q[1])
            dist = 0 if q[0] <= pred <= q[1] else min(abs(pred - q[0]), abs(pred - q[1]))
            if dist <= tol and (best is None or abs(mid - pred) < abs(0.5 * (best[0] + best[1]) - pred)):
                best = q
        if best is None:
            gap += 1
            if gap > max_gap:
                break
            continue
        gap = 0
        ln = best[1] - best[0] + 1
        mid = 0.5 * (best[0] + best[1])
        # clean: a run as long as the line (not merged with a marker or another curve, not a dash end)
        clean = 0.7 * exp_len - 2 <= ln <= 1.25 * exp_len + 3
        if clean:
            pts[c] = (mid, ln, True)
            hist.append((c, mid))
        else:
            pts[c] = (pred, ln, False)  # merged or partial: follow the extrapolation
    return pts


def wide(pts, c, half):
    return [(cc, pts[cc][0]) for cc in range(c - half, c + half + 1) if cc in pts and pts[cc][2]]


def read_traced(cal, pts, at, half=70):
    """Readings at the requested x from a trace: a quadratic in the column, fitted to the run middles of
    the clean columns (run no longer than the line) within +-half px, refitted twice after dropping
    columns more than 3 px off (a marker or the other curve touching the line). Read only when at
    least 8 clean columns remain on each side. Interval: 2 px for the line middle, the largest
    remaining residual, the y misfit, and the slope times the x misfit."""
    out = []
    for x in at:
        c = int(round(col_of(cal, x)))
        one = _fit_at(cal, pts, c, half)
        if one is None:  # a marker or gap too wide for the window: try a window twice as wide
            one = _fit_at(cal, pts, c, 2 * half)
        if one is None:  # near the end of a dashed stretch: accept 4 clean columns on the short side
            one = _fit_at(cal, pts, c, 2 * half, side=4)
        if one is None:
            out.append({"x": x, "y": None, "note": "curve hidden (marker, letter, other curve, axis) or not drawn here"})
            continue
        r, dpx, note = one
        y = to_y(cal, r)
        dy = dpx * abs(cal["ay"])
        out.append({"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "px_lo": float(r + dpx), "px_hi": float(r - dpx), "note": note})
    return out


def _fit_at(cal, pts, c, half, side=8):
    """Row of the curve at column c from the clean columns within +-half (at least `side` on each side
    and 30 in all), or None."""
    near = wide(pts, c, half)
    cc = np.array([q[0] for q in near], float) - c
    rr = np.array([q[1] for q in near], float)
    keep = np.ones(len(cc), bool)
    coef = None

    def enough(k):
        return (cc[k] < 0).sum() >= side and (cc[k] > 0).sum() >= side and k.sum() >= 30

    for _ in range(3):
        if not enough(keep):
            return None
        coef = np.polyfit(cc[keep], rr[keep], 2)
        keep = np.abs(np.polyval(coef, cc) - rr) <= 3.0
    if not enough(keep):
        return None
    r = float(coef[-1])
    sl = float(coef[-2])
    res = float(np.max(np.abs(np.polyval(coef, cc[keep]) - rr[keep])))
    # nearest clean column on each side: the width of the gap bridged
    gap = float(min(-cc[keep][cc[keep] < 0].max(), cc[keep][cc[keep] > 0].min()))
    dpx = 2.0 + res + cal["misy"] + abs(sl) * cal["misx"] + (0.05 * gap if gap > 20 else 0.0)
    note = ("quadratic through %d clean columns within %d px (max residual %.1f px; nearest clean column %.0f px away)"
            % (int(keep.sum()), half, res, gap))
    return r, dpx, note


def curve_at(image, at, seeds):
    """Read one curve at the requested x. seeds: [(x, y)] rough points (mV, mA/cm2) that only say which
    curve is meant; the curve is traced left and right from each."""
    cal = calibrate(image)
    pts = {}
    for sx, sy in seeds:
        for d in (-1, 1):
            # each seed is followed for at most 11 mV, so that a trace cannot wander far onto another curve
            for c, v in trace(cal, sx, sy, d, stop_x=sx + 11.0 * d).items():
                if c not in pts or (v[2] and not pts[c][2]):
                    pts[c] = v
    return read_traced(cal, pts, [float(a) for a in at])


def markers_at(image, at, kind, tol_mV=2.5):
    """Markers (kind 'circle' or 'cross') nearest each requested x. For each x the marker with its centre
    within tol_mV is taken (when several, the nearest of those with at least 40 % of the largest
    response, which leaves out the small x-like responses of tick-label digits); the reading is reported at the requested x, the centre read is
    in the note. Interval: the marker centring (a quarter of a ring, 5 px; half an arm for a cross,
    7 px) plus the y misfit of the calibration."""
    cal = calibrate(image)
    if kind == "circle":
        found = [(c, r, w * h) for c, r, w, h in circles(cal)]
        ring = 5.0
    else:
        found = crosses(cal)
        ring = 7.0
    out = []
    for a in at:
        x = float(a)
        near = [q for q in found if abs(to_x(cal, q[0]) - x) <= tol_mV]
        if not near:
            out.append({"x": x, "y": None, "note": "no %s found within %.1f mV of this x (hidden by a curve, the axis or a mark on the scan)" % (kind, tol_mV)})
            continue
        # strong responses (at least 40 % of the strongest nearby) are markers; of these the nearest in x
        big = max(q[2] for q in near)
        c, r, _ = min((q for q in near if q[2] >= 0.4 * big), key=lambda q: abs(to_x(cal, q[0]) - x))
        y = to_y(cal, r)
        dpx = ring + cal["misy"]
        dy = dpx * abs(cal["ay"])
        out.append({"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "px_lo": float(r + dpx), "px_hi": float(r - dpx),
                    "note": "%s centre read at %.1f mV; interval %.0f px centring + %.1f px y misfit" % (kind, to_x(cal, c), ring, cal["misy"])})
    return out


def point_readings(cal, pts, kind, ring_px):
    out = []
    for c, r in pts:
        x = to_x(cal, c)
        y = to_y(cal, r)
        dpx = ring_px + cal["misy"]
        dy = dpx * abs(cal["ay"])
        out.append({"x": round(float(x), 1), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(r)], "px_lo": float(r + dpx), "px_hi": float(r - dpx),
                    "note": "%s; interval: %.0f px of centring plus %.1f px y misfit; x read from the centre column"
                            % (kind, ring_px, cal["misy"])})
    out.sort(key=lambda d: d["x"])
    return out
