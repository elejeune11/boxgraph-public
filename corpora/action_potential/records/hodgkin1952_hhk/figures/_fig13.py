"""Shared calibration for the I-V figures of this paper (Fig. 13 main panel and inset, Fig. 10).

The axes are drawn lines crossing at the origin, with short tick marks crossing them; on the scan the
two axes are not exactly perpendicular (Fig. 13: the abscissa rises 6 px over 1550 px, the ordinate
leans 19 px over 2200 px), so the calibration is oblique (affine):

- each axis is a least-squares line through the centre of its dark band, taken at every column (or
  row) where the band is no wider than the plain axis line;
- ticks are where the band is at least 10 px wider than the plain line, on both sides of it;
- a tick is labelled by its index from the origin times the step (10 mV along the abscissa; the
  ordinate step depends on the panel), and the printed labels are matched in the docstring of each
  reading; the tick under the crossing is 0;
- a point is mapped by splitting its offset from the origin along the two axis directions, then
  converting the two coordinates with the tick fits. The misfit is the largest tick residual in px.
"""
import numpy as np


def group(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def lattice(cands, origin, step_guess):
    """Index each candidate on a regular grid from origin; keep those within 15% of a step."""
    c = np.array(cands, float)
    step = step_guess
    for _ in range(2):
        k = np.round((c - origin) / step)
        ok = np.abs(c - origin - k * step) < 0.15 * abs(step)
        kk = k[ok & (k != 0)]
        step = float(np.median((c[ok & (k != 0)] - origin) / kk))
    k = np.round((c - origin) / step)
    res = np.abs(c - origin - k * step)
    ok = res < 0.15 * abs(step)
    best = {}
    for ci, ki, ri in zip(c[ok], k[ok], res[ok]):
        if ki not in best or ri < best[ki][1]:
            best[ki] = (ci, ri)
    ks = sorted(best)
    return np.array([best[q][0] for q in ks]), np.array(ks)


def fit(px, val):
    a, b = np.polyfit(px, val, 1)
    return float(a), float(b), float(np.max(np.abs(np.polyval([a, b], px) - val)) / abs(a))


def _runs_at(line, centre):
    """The dark run of a 1-D boolean array that contains (or is nearest) index `centre`."""
    idx = np.nonzero(line)[0]
    if idx.size == 0:
        return None
    best = None
    for g in group(idx.tolist()):
        d = 0 if g[0] <= centre <= g[-1] else min(abs(g[0] - centre), abs(g[-1] - centre))
        if best is None or d < best[0]:
            best = (d, g[0], g[-1])
    return best


def axis_line(dark, guess, along, transpose=False, search=40):
    """Fit the axis line across `along` (columns for the abscissa). Returns slope, intercept, width,
    and the (position, lo, hi) of the band at each position along it."""
    d = dark.T if transpose else dark
    prof = []
    # follow the line from where it is found, both ways, letting the centre drift with a lean
    along = list(along)
    start = int(np.argmin([abs(p - along[len(along) // 2]) for p in along]))
    for seq in (along[start:], along[:start][::-1]):
        g = float(guess)
        tol = search  # until the line is first met, then 3 px
        for p in seq:
            lo = max(int(g) - search, 0)
            r = _runs_at(d[lo:int(g) + search, p], g - lo)
            if r is None or r[0] > tol or (tol > 3 and r[2] - r[1] >= 14):
                continue
            tol = 3
            if r[2] - r[1] < 14:
                g = 0.5 * (r[1] + r[2]) + lo
            prof.append((p, r[1] + lo, r[2] + lo))
    prof.sort()
    # keep the longest stretch without a gap of more than 40 px: the drawn axis itself
    chains = group([int(q[0]) for q in prof], gap=40)
    keep = set(max(chains, key=len))
    prof = np.array([q for q in prof if int(q[0]) in keep], float)
    w = prof[:, 2] - prof[:, 1] + 1
    width = float(np.median(w))
    plain = w <= width + 2
    a, b = np.polyfit(prof[plain, 0], 0.5 * (prof[plain, 1] + prof[plain, 2]), 1)
    resid = 0.5 * (prof[:, 1] + prof[:, 2]) - np.polyval([a, b], prof[:, 0])
    plain = plain & (np.abs(resid) < 2)
    a, b = np.polyfit(prof[plain, 0], 0.5 * (prof[plain, 1] + prof[plain, 2]), 1)
    return float(a), float(b), width, prof


def ticks(prof, a, b, width, extra=5):
    """Positions along the axis where the band reaches `extra` px beyond the plain line on both sides."""
    out = []
    for p, lo, hi in prof:
        c = a * p + b
        if lo <= c - width / 2 - extra and hi >= c + width / 2 + extra:
            out.append(int(p))
    return [float(np.mean(g)) for g in group(out) if 2 <= len(g) <= 14]


def calibrate(image, y_step, x_step=10.0, box=None, extra=5):
    """box = (c0, r0, c1, r1): the part of the crop holding this panel's axes (default: all)."""
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    c0, r0, c1, r1 = box if box else (0, 0, W, H)
    sub = dark[r0:r1, c0:c1]
    row_guess = int(np.argmax(sub.sum(axis=1))) + r0
    col_guess = int(np.argmax(sub.sum(axis=0))) + c0
    ra, rb, rw, rprof = axis_line(dark, row_guess, range(c0, c1))            # row = ra*col + rb
    ca, cb, cw, cprof = axis_line(dark, col_guess, range(r0, r1), True)      # col = ca*row + cb
    # origin: intersection of the two lines
    oc = (ca * rb + cb) / (1 - ca * ra)
    orow = ra * oc + rb
    xt = [t for t in ticks(rprof, ra, rb, rw, extra) if abs(t - oc) > cw]
    yt = [t for t in ticks(cprof, ca, cb, cw, extra) if abs(t - orow) > rw]
    d = np.diff(sorted(xt))
    xp, xk = lattice(xt + [oc], oc, float(np.median(d[d > 20])))
    ax, bx, misx = fit(xp, xk * x_step)
    d = np.diff(sorted(yt))
    yp, yk = lattice(yt + [orow], orow, float(np.median(d[d > 20])))
    ay, by, misy = fit(yp, -yk * y_step)
    return {"dark": dark, "ra": ra, "rb": rb, "rw": rw, "ca": ca, "cb": cb, "cw": cw,
            "oc": oc, "or": orow, "ax": ax, "bx": bx, "misx": misx, "nx": len(xp),
            "xk": [int(k) for k in xk], "ay": ay, "by": by, "misy": misy, "ny": len(yp),
            "yk": [int(k) for k in yk], "yt_px": yp, "yt_k": yk, "y_step": y_step}


def to_data(cal, col, row):
    """Oblique mapping: offset from the origin split along the abscissa (1, ra) and ordinate (ca, 1)."""
    dc, dr = col - cal["oc"], row - cal["or"]
    det = 1 - cal["ra"] * cal["ca"]
    s = (dc - cal["ca"] * dr) / det
    t = (dr - cal["ra"] * dc) / det
    return cal["ax"] * (cal["oc"] + s) + cal["bx"], cal["ay"] * (cal["or"] + t) + cal["by"], t


def tick_residual(cal, row):
    """Largest misfit (px) of the two ordinate ticks either side of `row` (local calibration error)."""
    yp, yk = cal["yt_px"], cal["yt_k"]
    pred = (-yk * cal["y_step"] - cal["by"]) / cal["ay"]
    res = np.abs(yp - pred)
    order = np.argsort(np.abs(yp - row))[:2]
    return float(res[order].max())


def filled_dots(dark, inside, min_d=17):
    """Centres of filled dots: what survives an opening with a disk of diameter `min_d` (thicker than
    any drawn line or letter stroke), with an area between a quarter and three times the median dot."""
    from scipy import ndimage as ndi
    yy, xx = np.mgrid[:min_d, :min_d]
    disk = (yy - min_d // 2) ** 2 + (xx - min_d // 2) ** 2 <= (min_d / 2) ** 2
    op = ndi.binary_opening(dark, structure=disk)
    lab, n = ndi.label(op)
    comps = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        c, r = float(cc.mean()), float(rr.mean())
        if inside(c, r):
            comps.append((c, r, rr.size, int(np.ptp(rr)) + 1, int(np.ptp(cc)) + 1))
    if not comps:
        return []
    # a dot is the size of the typical dot: the bigger half of the candidates sets it (letters,
    # digit parts and stray marks that survive the opening are smaller)
    big = sorted(q[2] for q in comps)[len(comps) // 2:]
    med = float(np.median(big))
    side = float(np.median([min(q[3], q[4]) for q in comps if q[2] >= med * 0.8]))
    return [q for q in comps if 0.85 * med <= q[2] <= 1.6 * med and min(q[3], q[4]) >= 0.9 * side
            and max(q[3], q[4]) <= 1.3 * min(q[3], q[4])]


def open_circles(dark, inside, min_area=120, max_side=19):
    """Centres of open circles: enclosed white holes of roughly square extent (digit holes are smaller
    or elongated). The centre is the middle of the hole's bounding box."""
    from scipy import ndimage as ndi
    holes = ndi.binary_fill_holes(dark) & ~dark
    lab, n = ndi.label(holes)
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if rr.size < min_area:
            continue
        h, w = int(np.ptp(rr)) + 1, int(np.ptp(cc)) + 1
        if max(h, w) > max_side or max(h, w) > 1.4 * min(h, w):
            continue
        c, r = 0.5 * (cc.min() + cc.max()), 0.5 * (rr.min() + rr.max())
        if inside(c, r):
            out.append((float(c), float(r), rr.size, h, w))
    return out


def readings(cal, pts, kind, centring=3.0):
    out = []
    for c, r, *_ in pts:
        x, y, _t = to_data(cal, c, r)
        dpx = centring + tick_residual(cal, r)
        dy = dpx * abs(cal["ay"])
        out.append({"x": round(float(x), 2), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(r)], "px_lo": float(r + dpx), "px_hi": float(r - dpx),
                    "note": "%s; interval: %.0f px centring plus %.1f px local tick misfit; x by the oblique "
                            "axes (misfit %.1f px, 1 px = %.2f mV)" % (kind, centring, dpx - centring,
                                                                      cal["misx"], abs(cal["ax"]))})
    out.sort(key=lambda d: d["x"])
    return out


def row_of(cal, col, y):
    """Pixel row of value y on the vertical through `col` (for drawing intervals)."""
    t_row = (y - cal["by"]) / cal["ay"]
    dc = col - cal["oc"]
    return t_row + cal["ra"] * dc  # approximately: ordinate offset plus the abscissa's rise


def perpendicular_y(cal, row):
    """y if the ordinate value were read straight across the row (the non-oblique alternative)."""
    return cal["ay"] * row + cal["by"]
