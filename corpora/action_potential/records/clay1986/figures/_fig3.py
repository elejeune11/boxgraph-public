"""Fig. 3 (p. 3): tau_tail^-1 against K_o. Calibration, marker finding and the fitted curve.
Markers that touch the curve or each other are found by sliding a shape over the ink: a disc or a ring of
the size the isolated circles have, or the isolated triangle, diamond and square of the same figure.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_clay", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_clay.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)

# seeds (column, row) in the crop
SEEDS = {
    "disc": [(720, 293), (855, 529), (994, 664), (1217, 987), (1376, 1043)],   # C83.13
    "ring": [(830, 483), (964, 713), (1156, 896), (1366, 968), (1374, 946)],   # C83.14
    "triangle": [(1046, 803), (1251, 977), (1433, 1130)],                      # C83.12
    "square": [(831, 403), (1926, 1290)],                                      # C81.19
    "diamond": [(691, 260), (1922, 1060)],                                     # C81.67
}
ISOLATED = {"triangle": 2, "square": 1, "diamond": 1}


def calibrate(m):
    x = H.Line(list(zip(H.ticks_x(m, (1510, 1530), [546, 826, 1100, 1374, 1646, 1918]), [0, 100, 200, 300, 400, 500])))
    rows = H.ticks_y(m, (572, 596), [168, 860])
    # the abscissa is the zero of the ordinate; it is drawn slightly tilted, so its row is taken at both ends
    left, right = (np.mean(H.nearest_run(m[1400:1600, c], 150)) + 1400 for c in (600, 1900))
    y = H.Line([(rows[0], 0.6), (rows[1], 0.3), (left, 0.0)])
    return x, y, (left - right) / 1300


def _shape(kind, m):
    """(ink pixels, paper pixels) of a shape, as offsets from its centre."""
    if kind in ("disc", "ring"):
        r = np.arange(-34, 35)
        cc, rr = np.meshgrid(r, r)
        d = np.hypot(cc, rr)
        if kind == "disc":
            on, off = d <= 23, (d > 27) & (d <= 33)
        else:
            on, off = (d <= 27) & (d >= 20), d <= 15
        return np.stack([rr[on], cc[on]]), np.stack([rr[off], cc[off]])
    c, r = SEEDS[kind][ISOLATED[kind]]
    win = m[r - 45:r + 46, c - 45:c + 46]
    rows, cols = np.where(win.any(axis=1))[0], np.where(win.any(axis=0))[0]
    r0, c0 = (rows[0] + rows[-1]) / 2, (cols[0] + cols[-1]) / 2  # centre of the bounding box
    rr, cc = np.where(win)
    on = np.round(np.stack([rr - r0, cc - c0])).astype(int)
    from scipy.ndimage import binary_fill_holes

    hole = binary_fill_holes(win) & ~win
    if hole.sum() > 60:  # open symbol: its hole must be paper
        rr, cc = np.where(hole)
    else:
        rr, cc = np.where(~win & (np.arange(91)[:, None] >= rows[0] - 6) & (np.arange(91)[:, None] <= rows[-1] + 6)
                          & (np.arange(91)[None, :] >= cols[0] - 6) & (np.arange(91)[None, :] <= cols[-1] + 6))
    return on, np.round(np.stack([rr - r0, cc - c0])).astype(int)


def place(m, kind, seed, reach=16):
    """The position within `reach` pixels of the seed where the shape's ink is on ink and its paper on paper.
    Returns column, row and the spread in rows of the positions that fit nearly as well."""
    on, off = _shape(kind, m)
    best = []
    for dr in range(-reach, reach + 1):
        for dc in range(-reach, reach + 1):
            r, c = seed[1] + dr, seed[0] + dc
            s = m[r + on[0], c + on[1]].mean() - 0.5 * m[r + off[0], c + off[1]].mean()
            best.append((s, c, r))
    b = np.array(best)
    good = b[b[:, 0] >= b[:, 0].max() - 0.015]
    return float(good[:, 1].mean()), float(good[:, 2].mean()), float(np.ptp(good[:, 2])) / 2


def points(image, kind, label):
    m = H.ink(image)
    x, y, tilt = calibrate(m)
    out = []
    for i, s in enumerate(SEEDS[kind]):
        c, r, sp = place(m, kind, s)
        # scanned pixel, calibration, near-equal positions, and the tilt of the abscissa, added
        e = H.NATIVE + y.misfit + sp + abs(tilt) * (c - 546) / 2
        if kind == "triangle":
            e += 5  # the centre of the bounding box is not the centroid
        v = float(y.value(r))
        d = abs(y.b) * e
        out.append({"x": round(float(x.value(c)), 1), "y": v, "lo": v - d, "hi": v + d, "px": [c, r],
                    "px_lo": r + e, "px_hi": r - e, "note": label})
    return sorted(out, key=lambda q: q["x"])


COURSE = [(750, 332), (804, 455), (889, 600), (1007, 729), (1125, 836), (1232, 916), (1339, 975), (1500, 1050),
          (1650, 1096), (1821, 1139), (1912, 1165)]


def curve(image, at):
    m = H.ink(image)
    x, y, tilt = calibrate(m)
    cs, rs = np.array(COURSE, float).T
    out = []
    for k in at:
        c = float(x.pixel(k))
        run = H.nearest_run(m[:, int(round(c))], np.interp(c, cs, rs))
        r = (run[0] + run[1]) / 2
        if abs(r - np.interp(c, cs, rs)) > 25 or run[1] - run[0] > 36:
            out.append({"x": k, "y": None, "note": f"curve not clear of a marker (rows {run[0]} to {run[1]})"})
            continue
        e = max(H.NATIVE, (run[1] - run[0] + 1) / 4) + y.misfit + abs(tilt) * (c - 546) / 2
        v = float(y.value(r))
        out.append({"x": k, "y": v, "lo": v - abs(y.b) * e, "hi": v + abs(y.b) * e, "px": [c, r],
                    "px_lo": r + e, "px_hi": r - e, "note": "solid line"})
    return out
