"""Shared helpers for the calibrated readings of FitzHugh (1961), Figs. 5, 10 and 11.

Everything is found in the rendered image: ink is gray < 128; an axis is the longest straight
ink line in a search band; its ticks are short stubs leaving the line on one side; the ticks
are matched to the printed labels by choosing, among the stubs found, those that fit a straight
pixel-to-value line best (the axis crossing counts as the value 0 where the other axis passes
through 0). Curves are followed column by column from a seed found in the image
(`boxgraph.digitize.trace`), and each value's interval is the half height of the ink run, plus
half a pixel, plus the local slope times the x misfit, plus the y misfit.
"""

import itertools

import numpy as np


def ink(image):
    g = image[..., :3].astype(float).mean(axis=2)
    return g < 128


def runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def vline(m, c0, c1, r0=0, r1=None):
    """The vertical axis line: the column with most ink in [c0, c1), and its thickness."""
    sub = m[r0:r1, c0:c1].sum(axis=0)
    best = int(np.argmax(sub))
    cols = [c for c in range(len(sub)) if sub[c] > 0.6 * sub[best] and abs(c - best) < 25]
    return c0 + min(cols), c0 + max(cols)


def hline(m, r0, r1, c0=0, c1=None):
    sub = m[r0:r1, c0:c1].sum(axis=1)
    best = int(np.argmax(sub))
    rows = [r for r in range(len(sub)) if sub[r] > 0.6 * sub[best] and abs(r - best) < 25]
    return r0 + min(rows), r0 + max(rows)


def stubs_v(m, c_l, c_r, side, length, r0, r1, frac=0.8, clear=None):
    """Rows where a horizontal stub of about `length` px leaves the vertical line on `side`
    (-1 left, +1 right). With `clear`, the band beyond the stub (from length + 5 to `clear` px)
    must be nearly empty, which drops dashed lines and curves crossing the axis."""
    if side < 0:
        band = m[:, c_l - length: c_l - 3]
        far = m[:, max(c_l - clear, 0): c_l - length - 5] if clear else None
    else:
        band = m[:, c_r + 3: c_r + length]
        far = m[:, c_r + length + 5: c_r + clear] if clear else None
    ok = band.mean(axis=1) >= frac
    if far is not None:
        ok &= far.mean(axis=1) < 0.2
    ok[:r0] = False
    ok[r1:] = False
    return [(a + b - 1) / 2.0 for a, b in runs(ok)]


def stubs_h(m, r_t, r_b, side, length, c0, c1, frac=0.8, clear=None):
    """Columns where a vertical stub leaves the horizontal line (side -1 above, +1 below)."""
    if side < 0:
        band = m[r_t - length: r_t - 3, :]
        far = m[max(r_t - clear, 0): r_t - length - 5, :] if clear else None
    else:
        band = m[r_b + 3: r_b + length, :]
        far = m[r_b + length + 5: r_b + clear, :] if clear else None
    ok = band.mean(axis=0) >= frac
    if far is not None:
        ok &= far.mean(axis=0) < 0.2
    ok[:c0] = False
    ok[c1:] = False
    return [(a + b - 1) / 2.0 for a, b in runs(ok)]


def match(cands, values, fixed=(), descending=False):
    """Choose len(values) of the candidate pixel positions (in order) that, with the `fixed`
    (pixel, value) pairs, fit value = a + b * pixel best. Values increase with the pixel
    (columns) or, with `descending`, decrease (rows). Returns a, b, misfit_px, chosen."""
    best = None
    k = min(len(values), len(cands))
    # with fewer stubs than labels, every ordered subset of the labels is tried
    value_sets = [sorted(v, reverse=descending) for v in itertools.combinations(values, k)]
    if k < 2 and not fixed:
        raise RuntimeError(f"too few ticks among {cands}")
    for combo in itertools.combinations(sorted(cands), k):
        px = list(combo)
        for vals in value_sets:
            p = np.array(px + [f[0] for f in fixed], float)
            v = np.array(list(vals) + [f[1] for f in fixed], float)
            b, a = np.polyfit(p, v, 1)
            mis = float(np.max(np.abs((v - (a + b * p)) / b)))
            if best is None or mis < best[2]:
                best = (float(a), float(b), mis, list(zip(px, vals)))
    if best is None:
        raise RuntimeError(f"no ticks among {cands}")
    a, b, mis, chosen = best
    return a, b, max(mis, 0.5), chosen


def seed_run(m, col, r0, r1, pick):
    """The centre row of the top (pick='top') or bottom ink run in a column between r0 and r1."""
    rr = [(a, b) for a, b in runs(m[r0:r1, col])]
    if not rr:
        raise RuntimeError(f"no ink in column {col}")
    if isinstance(pick, int):
        a, b = rr[pick]
    else:
        a, b = rr[0] if pick == "top" else rr[-1]
    return r0 + (a + b - 1) / 2.0


def read_path(path, cal, at, x_to_px=None):
    """Values of a traced path at the x positions asked."""
    xa, xb, xmis = cal["x"]
    ya, yb, ymis = cal["y"]
    out = []
    for xv in at:
        xv = float(xv)
        pc = (xv - xa) / xb
        col = int(np.floor(pc))
        if col not in path:
            out.append({"x": xv, "y": None, "note": "the traced curve does not reach this x"})
            continue
        centre, half, amb = path[col]
        nb = [path[k][0] for k in (col - 2, col + 2) if k in path]
        slope = abs(nb[-1] - nb[0]) / 4.0 if len(nb) == 2 else 0.0
        if amb:
            out.append({"x": xv, "y": None, "px": [pc, centre],
                        "note": "another line (axis, dashed line or curve) crosses here; not read"})
            continue
        h = half + 0.5 + slope * (abs(pc - (col + 0.5)) + xmis) + ymis
        y = ya + yb * centre
        lo, hi = ya + yb * (centre + h), ya + yb * (centre - h)
        out.append({"x": xv, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"run half-height {half:.1f} px, slope {slope:.2f}; misfit x {xmis:.1f}, y {ymis:.1f} px"})
    return out


def follow(m, seed, max_gap=12, blocked=None):
    """Follow one curve from a seed (column, row), column by column both ways. In each column the
    ink run nearest to where the recent path points is taken; its centre is the value. A run is
    marked ambiguous when it is taller than the line drawn at the local slope allows (another
    line merges with it) or when it touches a `blocked` pixel (an erased axis line).
    Returns column -> (centre, half height, ambiguous)."""
    H, W = m.shape
    c0 = int(seed[0])
    rr0 = [((a + b - 1) / 2.0, (b - a) / 2.0) for a, b in runs(m[:, c0])]
    if not rr0:
        return {}
    start = min(rr0, key=lambda r: abs(r[0] - seed[1]))
    # line width: the thinnest run met near the seed
    lw = start[1] * 2
    path = {c0: (start[0], start[1], False)}
    for step in (1, -1):
        hist = [(c0, start[0], start[1])]
        c, gap = c0 + step, 0
        while 0 <= c < W and gap <= max_gap:
            rec = hist[-12:]
            slope = (rec[-1][1] - rec[0][1]) / (rec[-1][0] - rec[0][0]) if len(rec) > 1 else 0.0
            pred = hist[-1][1] + slope * (c - hist[-1][0])
            cand = [((a + b - 1) / 2.0, (b - a) / 2.0, a, b) for a, b in runs(m[:, c])]
            cand = [r for r in cand if r[2] - 3 <= pred + 3 * abs(slope) + 20 and r[3] + 3 >= pred - 3 * abs(slope) - 20]
            if not cand:
                gap += 1
                c += step
                continue
            best = min(cand, key=lambda r: abs(r[0] - pred))
            centre, half, a, b = best
            expected = lw * (1 + slope * slope) ** 0.5 / 2.0 + abs(slope) / 2.0 + 2.0
            amb = half > 1.6 * expected + 3
            if blocked is not None:
                if (a > 0 and blocked[a - 1, c]) or (b < H and blocked[b, c]):
                    amb = True
            if not amb and abs(slope) < 0.3:
                lw = 0.9 * lw + 0.1 * (2 * half)
            if amb:
                centre = pred
            path[c] = (centre, half, amb)
            hist.append((c, centre, half))
            gap = 0
            c += step
    return path
