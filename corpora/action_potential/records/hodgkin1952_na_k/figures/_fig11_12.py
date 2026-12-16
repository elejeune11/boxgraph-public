"""Figs. 11 and 12 (p. 18): shared calibration and marker finders.

Each plot has a linear V axis (mV) and two linear ordinates, one on each side, with 0 at the
abscissa. Calibration, from the image only:
  * Abscissa: the darkest row band. Left spine: the darkest column band in the left quarter;
    right spine: the darkest column band in the right quarter.
  * x ticks: columns between the spines dark for 6-22 px just above the abscissa band, on a regular
    grid; the right spine is matched to the right-most label (0 mV) and each grid step is 10 mV
    (the labels are 10 mV apart).
  * y ticks of a spine: rows where the dark run beside the spine (either side) is at least 14 px
    longer than the spine's own width there; they lie on a regular grid with the abscissa as its
    zero, and each grid step is the difference of two neighbouring printed labels (given per axis).
    The misfit is the largest residual in px of a straight line through the ticks.
Markers:
  * circles and triangles: white holes enclosed by the marker, 12-40 px, classified by shape as in
    Figs. 9 and 10 (circle: fills 0.68-0.86 of its box and is symmetric both ways; upright
    triangle: fills 0.38-0.66, wide at the bottom, narrow at the top, about half width at
    mid-height, left-right symmetric). Marker centre = hole centroid. Holes cut by the abscissa
    (markers sitting on it) are left out.
  * crosses: pixels from which all four half-diagonals of 14 px are at least 85 % dark.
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


def _spine(cols, lo, hi):
    sp = int(np.argmax(cols[lo:hi])) + lo
    band = [c for c in range(sp - 15, sp + 16) if cols[c] > 0.5 * cols[sp]]
    return min(band), max(band)


def _yticks(dark, s0, s1, ab0, y0, step_value):
    H, W = dark.shape
    rows = []
    for r in range(5, ab0 - 6):
        lrun = 0
        while s0 - 1 - lrun >= 0 and dark[r, s0 - 1 - lrun]:
            lrun += 1
        rrun = 0
        while s1 + 1 + rrun < W and dark[r, s1 + 1 + rrun]:
            rrun += 1
        if max(lrun, rrun) >= 14 and max(lrun, rrun) < 200:
            rows.append(r)
    g = np.array([float(np.mean(q)) for q in group(rows) if 4 <= len(q) <= 24])
    d = np.diff(g)
    step = float(np.median(d[d > 40]))
    k = np.round((y0 - g) / step)
    ok = np.abs(y0 - g - k * step) < 0.2 * step
    pr = np.concatenate([g[ok], [y0]])
    pv = np.concatenate([k[ok] * step_value, [0.0]])
    a, b = np.polyfit(pr, pv, 1)
    mis = float(np.max(np.abs(np.polyval([a, b], pr) - pv)) / abs(a))
    return float(a), float(b), mis, int(ok.sum())


def calibrate(image, left_step, right_step):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    rows = dark.sum(axis=1)
    cols = dark.sum(axis=0)
    ax = int(np.argmax(rows))
    band = [r for r in range(ax - 15, ax + 16) if rows[r] > 0.5 * rows[ax]]
    ab0, ab1 = min(band), max(band)
    y0 = 0.5 * (ab0 + ab1)
    L0, L1 = _spine(cols, 0, W // 4)
    R0, R1 = _spine(cols, 3 * W // 4, W)
    xt = [c for c in range(L1 + 20, R0 - 10) if dark[ab0 - 22:ab0 - 5, c].all()]
    xg = np.array([float(np.mean(q)) for q in group(xt) if 4 <= len(q) <= 24])
    rc = 0.5 * (R0 + R1)
    d = np.diff(xg)
    step = float(np.median(d[d > 60]))
    k = np.round((xg - rc) / step)
    # markers sitting on the abscissa make tick-like blobs off the grid: keep ticks within 6 % of a step
    ok = np.abs(xg - rc - k * step) < 0.06 * step
    xp = np.concatenate([xg[ok], [rc]])
    xl = np.concatenate([10.0 * k[ok], [0.0]])
    axx, bxx = np.polyfit(xp, xl, 1)
    misx = float(np.max(np.abs(np.polyval([axx, bxx], xp) - xl)) / abs(axx))
    left = _yticks(dark, L0, L1, ab0, y0, left_step)
    right = _yticks(dark, R0, R1, ab0, y0, right_step)
    return {"dark": dark, "ab": (ab0, ab1), "L": (L0, L1), "R": (R0, R1), "ax": float(axx), "bx": float(bxx),
            "misx": misx, "nx": int(ok.sum()) + 1, "left": left, "right": right}


def to_x(cal, c):
    return cal["ax"] * c + cal["bx"]


def _classify(hole):
    h, w = hole.shape
    if not (12 <= h <= 40 and 12 <= w <= 40 and 0.6 <= h / w <= 1.6):
        return None
    fill = hole.sum() / float(h * w)
    lr = (hole & hole[:, ::-1]).sum() / float((hole | hole[:, ::-1]).sum())
    ud = (hole & hole[::-1]).sum() / float((hole | hole[::-1]).sum())
    k5 = max(1, h // 5)
    top5 = hole[:k5].sum(axis=1).mean() / w
    bot5 = hole[-k5:].sum(axis=1).mean() / w
    # Fig. 12's small triangles have thick strokes, so their hole is a rounded blob of at most
    # 23 px, wider at the bottom than at the top (circles' holes are 25 px or more)
    if h <= 23 and w <= 23 and bot5 - top5 >= 0.25 and lr >= 0.75:
        return "triangle_up"
    if 0.68 <= fill <= 0.86 and lr >= 0.85 and ud >= 0.85 and abs(h - w) <= 5:
        return "circle"
    if 0.38 <= fill <= 0.66 and lr >= 0.75:
        k = max(1, h // 5)
        top = hole[:k].sum(axis=1).mean() / w
        bot = hole[-k:].sum(axis=1).mean() / w
        mid = hole[h // 2 - k // 2:h // 2 + k // 2 + 1].sum(axis=1).mean() / w
        if bot > 0.55 and top < 0.3 and 0.3 < mid < 0.75:
            return "triangle_up"
    return None


def holes(cal):
    dark = cal["dark"]
    filled = ndi.binary_fill_holes(dark) & ~dark
    lab, n = ndi.label(filled)
    out = []
    for i, s in enumerate(ndi.find_objects(lab), start=1):
        if s[1].start < cal["L"][1] + 5 or s[1].stop > cal["R"][0] - 3 or s[0].stop > cal["ab"][0] - 2:
            continue
        hole = lab[s] == i
        kind = _classify(hole)
        rr, cc = np.nonzero(hole)
        out.append((kind, float(cc.mean() + s[1].start), float(rr.mean() + s[0].start)))
    return out


def crosses(cal, L=14, frac=0.85):
    dark = cal["dark"].astype(float)
    H, W = dark.shape
    pad = L + 2
    p = np.pad(dark, pad)
    arms = []
    for dr, dc in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
        acc = np.zeros_like(dark)
        for k in range(1, L + 1):
            acc += p[pad + dr * k:pad + dr * k + H, pad + dc * k:pad + dc * k + W]
        arms.append(acc / L)
    resp = (np.minimum.reduce(arms) >= frac) & cal["dark"]
    resp[:, :cal["L"][1] + 10] = False
    resp[:, cal["R"][0] - 5:] = False
    resp[cal["ab"][0] - 3:, :] = False  # below the abscissa: the minus signs of the labels
    lab, n = ndi.label(ndi.binary_dilation(resp, iterations=3))
    out = []
    for i, s in enumerate(ndi.find_objects(lab), start=1):
        rr, cc = np.nonzero((lab[s] == i) & resp[s])
        if rr.size >= 5:
            out.append(("cross", float(cc.mean() + s[1].start), float(rr.mean() + s[0].start)))
    return out


def markers(image, kind, side, left_step, right_step, ring=6.0):
    """All markers of one kind, read against the left or right ordinate."""
    cal = calibrate(image, left_step, right_step)
    a, b, mis, n = cal[side]
    found = crosses(cal) if kind == "cross" else [q for q in holes(cal) if q[0] == kind]
    out = []
    for _, c, r in sorted(found, key=lambda q: q[1]):
        y = a * r + b
        dpx = ring + mis
        dy = dpx * abs(a)
        out.append({"x": round(float(to_x(cal, c)), 1), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [c, r], "px_lo": r + dpx, "px_hi": r - dpx,
                    "note": "%s centre on the %s scale (%d ticks); interval %.0f px centring + %.1f px y misfit; x misfit %.1f px"
                            % (kind, side, n, ring, mis, cal["misx"])})
    return out
