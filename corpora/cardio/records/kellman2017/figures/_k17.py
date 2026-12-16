"""Shared reading code for the MATLAB-style figures of kellman2017 (Figs. 3, 6, 7, 8, 10, 13).

Every panel is a black frame with a dotted grid at the labelled ticks. Calibration, all from the
image:
  frame: the rows and columns whose dark-pixel count is at least 70% of the largest (the four frame
    lines, even where a curve hides part of one; legend borders and dotted grid lines are shorter); the first and last cluster of each are the frame sides.
  grid: columns (rows) inside the frame, 12 px or more from it, whose dark fraction over the frame
    interior is 12-85% and that break into 8 or more dark runs (a dotted line; legend borders and
    curves are solid and short). Clusters of such columns are the grid lines; each is matched, in
    order, to the label values the spec gives. The frame sides are matched to the values the spec
    gives for them (None: not used). A straight-line fit of pixel to value; its largest misfit, in
    value units, is added to every interval.
Pixels are classed by colour: dark (grey level < 110, nearly grey), blue (b > 140, r and g < 130,
b - r > 60), red (r > 140, g and b < 130, r - b > 60).
"""

import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve


def classes(image):
    a = np.asarray(image)[..., :3].astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(axis=2), a.min(axis=2)
    dark = ((r + g + b) / 3 < 110) & (mx - mn < 70)
    blue = (b > 140) & (r < 130) & (g < 130) & (b - r > 60)
    red = (r > 140) & (g < 130) & (b < 130) & (r - b > 60)
    return {"dark": dark, "blue": blue, "red": red}


def _clusters(idx, gap=3):
    out = []
    for i in sorted(int(v) for v in idx):
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def frame(dark):
    """(top, bottom, left, right) frame lines, pixel centres."""
    rows = dark.sum(axis=1)
    cols = dark.sum(axis=0)
    rc = _clusters(np.nonzero(rows >= 0.7 * rows.max())[0])
    cc = _clusters(np.nonzero(cols >= 0.7 * cols.max())[0])
    if len(rc) < 2 or len(cc) < 2:
        raise ValueError("frame not found")
    return (float(np.mean(rc[0])), float(np.mean(rc[-1])), float(np.mean(cc[0])), float(np.mean(cc[-1])))


def _runs(v):
    v = v.astype(np.int8)
    d = np.diff(np.concatenate([[0], v, [0]]))
    return int((d == 1).sum())


def grid(dark, fr, axis, lo=0.12, hi=0.85, min_runs=8, margin=12):
    """Pixel centres of the dotted grid lines: axis 'x' gives columns, 'y' rows."""
    t, b, l, r = (int(round(v)) for v in fr)
    sub = dark[t + margin:b - margin, l + margin:r - margin]
    if axis == "y":
        sub = sub.T
        off = t + margin
    else:
        off = l + margin
    frac = sub.mean(axis=0)
    good = [k for k in range(sub.shape[1]) if lo <= frac[k] <= hi and _runs(sub[:, k]) >= min_runs]
    out = []
    for c in _clusters(good):
        w = frac[c]
        out.append(off + float(np.sum(np.array(c) * w) / np.sum(w)))
    return out


def _regular(g, n, tol=0.05):
    """The n candidates that form one evenly spaced sequence (each step within `tol` of the mean
    step so far): legend text rows also pass the dotted-line test but are not on the grid's even
    spacing. Of several such sequences, the one closest to a straight line. Returns g unchanged
    when none exists."""
    found = set()
    for i in range(len(g)):
        for j in range(i + 1, len(g)):
            step = g[j] - g[i]
            seq = [g[i], g[j]]
            while len(seq) < n:
                nxt = [v for v in g if abs(v - (seq[-1] + step)) <= tol * step]
                if not nxt:
                    break
                seq.append(nxt[0])
                step = (seq[-1] - seq[0]) / (len(seq) - 1)
            if len(seq) == n:
                found.add(tuple(seq))
    if not found:
        return g

    def resid(s):
        k = np.arange(len(s))
        p = np.polyfit(k, s, 1)
        return float(np.max(np.abs(np.polyval(p, k) - s)))

    return list(min(sorted(found), key=resid))


class Axis:
    def __init__(self, px, val):
        px, val = np.asarray(px, float), np.asarray(val, float)
        self.a, self.b = np.polyfit(px, val, 1)
        self.misfit = float(np.max(np.abs(self.a * px + self.b - val)))
        self.per_px = abs(self.a)
        self.n = len(px)

    def value(self, p):
        return float(self.a * p + self.b)

    def pixel(self, v):
        return float((v - self.b) / self.a)


def calibrate(dark, spec):
    """Axes from the frame and the grid; spec keys: xg, yg (grid label values in pixel order: x left
    to right, y top to bottom) and x_frame, y_frame ((left, right) and (top, bottom) values or None)."""
    fr = frame(dark)
    t, b, l, r = fr
    out = {}
    for name, sides, pos in (("x", (l, r), "xg"), ("y", (t, b), "yg")):
        g = grid(dark, fr, name, **spec.get("grid_" + name, {}))
        vals = list(spec[pos])
        if len(g) != len(vals):
            g = _regular(g, len(vals))
        if len(g) != len(vals):
            raise ValueError(f"{name}: found {len(g)} grid lines {[round(v) for v in g]}, expected {len(vals)}")
        px = list(g)
        out["g" + name] = list(g)
        fv = spec.get(name + "_frame") or (None, None)
        for p, v in zip(sides, fv):
            if v is not None:
                px.append(p)
                vals.append(v)
        out[name] = Axis(px, vals)
    out["frame"] = fr
    return out


def ring_scores(mask, R, band):
    """Fraction of a circle of radius R (1-px thin) lying on the mask dilated by `band`, for every
    centre: an open circular marker of that radius scores near 1 at its centre."""
    dil = ndimage.binary_dilation(mask, iterations=int(band))
    n = int(R + band + 2)
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    dist = np.hypot(yy, xx)
    k = (np.abs(dist - R) < 0.5).astype(float)
    k /= k.sum()
    return fftconvolve(dil.astype(float), k, mode="same")


def find_radius(mask, cols, fr, rmin, rmax):
    """The marker radius (px): the R in [rmin, rmax] whose ring score, summed over the best centre in
    each of the given marker columns, is highest; with a thin band (1 px) the score peaks at the
    true radius."""
    t, b, l, r = (int(round(v)) for v in fr)
    best = None
    for R in range(int(rmin), int(rmax) + 1):
        s = ring_scores(mask, R, 1)
        tot = 0.0
        for c in cols:
            c = int(round(c))
            tot += s[t:b, max(c - 3, 0):c + 4].max()
        if best is None or tot > best[1]:
            best = (R, tot)
    return best[0]


def read_ring(mask, cx, fr, R, cx_tol, band=3, drop=0.10, min_score=0.5):
    """The open-circle marker centred near column cx: the centre (column within cx +- cx_tol, any
    row inside the frame) with the highest ring score. The row interval is the run of rows around it
    whose best score (over the same columns) is within `drop` of the peak. None if the peak is below
    min_score."""
    t, b, l, r = (int(round(v)) for v in fr)
    s = ring_scores(mask, R, band)
    c0, c1 = max(int(cx - cx_tol), 0), int(cx + cx_tol) + 1
    prof = s[t:b, c0:c1]
    colbest = prof.max(axis=1)
    i = int(np.argmax(colbest))
    peak = float(colbest[i])
    if peak < min_score:
        return None
    j = int(np.argmax(prof[i]))
    # a thick ring scores its peak over a small patch of centres: take the centroid of the
    # connected patch within 0.02 of the peak
    lab, _ = ndimage.label(prof >= peak - 0.02)
    ii, jj = np.nonzero(lab == lab[i, j])
    i, j = int(round(ii.mean())), int(round(jj.mean()))
    lo = i
    while lo > 0 and colbest[lo - 1] >= peak - drop:
        lo -= 1
    hi = i
    while hi < len(colbest) - 1 and colbest[hi + 1] >= peak - drop:
        hi += 1
    return {"row": t + i, "col": c0 + j, "row_top": t + lo, "row_bot": t + hi, "score": peak}


def markers_at(image, at, spec):
    """Open-circle markers of one colour at the x positions `at` (a phantom's true [Gd] is where its
    marker sits). spec: calibration keys, colour, r_frac (min, max radius as fractions of the frame
    width), cx_tol_frac (column search half-width as a fraction of the radius), and skip (x values
    reported unreadable, with the reason)."""
    cl = classes(image)
    ax = calibrate(cl["dark"], spec)
    X, Y, fr = ax["x"], ax["y"], ax["frame"]
    mask = cl[spec["color"]]
    width = fr[3] - fr[2]
    cols = [X.pixel(float(v)) for v in at if float(v) not in spec.get("skip", {})]
    R = find_radius(mask, cols, fr, spec["r_frac"][0] * width, spec["r_frac"][1] * width)
    out = []
    for v in at:
        x = float(v)
        if x in spec.get("skip", {}):
            out.append({"x": x, "y": None, "note": spec["skip"][x]})
            continue
        cx = X.pixel(x)
        m = read_ring(mask, cx, fr, R, max(2, spec.get("cx_tol_frac", 0.4) * R), min_score=spec.get("min_score", 0.5))
        if m is None:
            out.append({"x": x, "y": None, "note": f"no {spec['color']} circle of radius {R} px found at this x"})
            continue
        y = Y.value(m["row"])
        ya, yb = Y.value(m["row_bot"] + 1), Y.value(m["row_top"] - 1)
        pad = Y.misfit
        lo, hi = min(ya, yb) - pad, max(ya, yb) + pad
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [m["col"], m["row"]],
                    "px_lo": m["row_top"] - 1, "px_hi": m["row_bot"] + 1,
                    "note": (f"{spec['color']} circle R={R}px score {m['score']:.2f}, centre col {m['col']} "
                             f"(x px {cx:.0f}); x misfit {X.misfit:.3g}, y misfit {Y.misfit:.3g}")})
    return out


def curve_at(image, at, spec):
    """One curve of a panel at the x positions `at`. Mask: spec['color'] ('dark', 'blue', 'red', or
    'grey' = grey level below spec['grey'] and nearly grey). Masked out: the frame, the legend box,
    the rows within 6 px of a horizontal grid line used in the calibration (and, from the columns
    used, those within 8 px of a vertical one), and anything in spec['skip_boxes'] (value boxes x0, x1, y0, y1).
    'ink' = mean level below spec['ink'], any hue (a black line under a tinted area).
    In each column within spec['window'] px of x, the mask's runs whose thickness lies in
    spec['thick'] (px) are listed top to bottom; columns with exactly spec['n'] runs (or one of the
    counts listed) are kept and the run of rank spec['rank'] (0 = top, -1 = bottom) is the curve. A straight line through those run centres
    (column, row) gives the row at x; the interval is the largest residual plus half the median run
    thickness plus 1 px, plus the calibration misfit. Fewer than 4 such columns: unreadable."""
    cl = classes(image)
    a = np.asarray(image)[..., :3].astype(int)
    if spec.get("calib_mask") == "ink":  # frame and grid partly under a tint: any hue, mean < 120
        cl["dark"] = a.mean(axis=2) < 120
    ax = calibrate(cl["dark"], spec)
    X, Y, fr = ax["x"], ax["y"], ax["frame"]
    if spec["color"] == "grey":
        mask = (a.mean(axis=2) < spec.get("grey", 150)) & (a.max(axis=2) - a.min(axis=2) < 70)
    elif spec["color"] == "ink":  # any hue, mean level below spec['ink'] (black seen through a tint)
        mask = a.mean(axis=2) < spec.get("ink", 120)
    else:
        mask = cl[spec["color"]].copy()
    t, b, l, r = (int(round(v)) for v in fr)
    mask[:t + 8] = False
    mask[b - 7:] = False
    mask[:, :l + 8] = False
    mask[:, r - 7:] = False
    if spec.get("legend", True):
        leg = legend_box(cl["dark"], fr)
        if leg:
            mask[leg[0] - 3:leg[1] + 4, leg[2] - 3:leg[3] + 4] = False
    if spec.get("mask_hgrid", True):
        for gy in ax["gy"]:
            mask[int(gy) - 6:int(gy) + 7] = False
    for x0, x1, y0, y1 in spec.get("skip_boxes", []):
        c0, c1 = sorted((int(X.pixel(x0)), int(X.pixel(x1))))
        r0, r1 = sorted((int(Y.pixel(y0)), int(Y.pixel(y1))))
        mask[r0:r1 + 1, c0:c1 + 1] = False
    vgrid = ax["gx"]
    tmin, tmax = spec.get("thick", (1, 1000))
    w = int(spec.get("window", 12))
    out = []
    for v in at:
        x = float(v)
        c = X.pixel(x)
        pts, th = [], []
        for col in range(int(c) - w, int(c) + w + 1):
            if col <= l + 4 or col >= r - 3 or any(abs(col - g) <= 8 for g in vgrid):
                continue
            v_ = mask[:, col].astype(np.int8)
            d = np.diff(np.concatenate([[0], v_, [0]]))
            st, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
            runs = [(s, e) for s, e in zip(st, en) if tmin <= e - s <= tmax]
            ns = spec["n"] if isinstance(spec["n"], (list, tuple)) else [spec["n"]]
            if len(runs) not in ns:
                continue
            s, e = runs[spec["rank"]]
            pts.append((col, (s + e - 1) / 2))
            th.append(e - s)
        if len(pts) < 4:
            out.append({"x": x, "y": None, "note": f"only {len(pts)} columns with {spec['n']} runs near this x"})
            continue
        cc, rr = np.array(pts).T
        p = np.polyfit(cc, rr, 1)
        row = float(np.polyval(p, c))
        res = float(np.max(np.abs(np.polyval(p, cc) - rr)))
        half = res + float(np.median(th)) / 2 + 1
        y = Y.value(row)
        ya, yb = Y.value(row + half), Y.value(row - half)
        out.append({"x": x, "y": y, "lo": min(ya, yb) - Y.misfit, "hi": max(ya, yb) + Y.misfit,
                    "px": [int(round(c)), int(round(row))], "px_lo": int(round(row - half)),
                    "px_hi": int(round(row + half)),
                    "note": (f"{len(pts)} columns, line residual {res:.1f}px, thickness {np.median(th):.0f}px; "
                             f"x misfit {X.misfit:.3g}, y misfit {Y.misfit:.3g}")})
    return out


def _longest(v):
    best, cur, start, bs = 0, 0, 0, 0
    for k, on in enumerate(v):
        if on:
            if cur == 0:
                start = k
            cur += 1
            if cur > best:
                best, bs = cur, start
        else:
            cur = 0
    return bs, bs + best


def legend_box(dark, fr):
    """(top, bottom, left, right) of the legend: the first two rows inside the frame (12 px or more
    from it) with a solid dark run of 15-90% of the frame width, their run's ends the sides."""
    t, b, l, r = (int(round(v)) for v in fr)
    W = r - l
    hits = []
    for row in range(t + 12, b - 12):
        a, e = _longest(dark[row, l + 12:r - 12])
        if 0.15 * W <= e - a <= 0.9 * W:
            hits.append((row, l + 12 + a, l + 12 + e))
    cl = _clusters([h[0] for h in hits])
    if len(cl) < 2:
        return None
    rows = {h[0]: h for h in hits}
    top, bot = rows[cl[0][0]], rows[cl[1][-1]]
    return (top[0], bot[0], min(top[1], bot[1]), max(top[2], bot[2]))


def _kernel(kind, s):
    """A thin (1-px) marker outline: 'plus' with arms of half-length s, 'square' of half-side s."""
    n = int(round(s))
    k = np.zeros((2 * n + 1, 2 * n + 1))
    if kind == "plus":
        k[n, :] = 1
        k[:, n] = 1
    else:
        k[0, :] = k[-1, :] = 1
        k[:, 0] = k[:, -1] = 1
    return k / k.sum()


def marker_size(mask):
    """Half-size of a single marker: the median of (bbox side - 1)/2 over the connected pieces of the
    mask that are nearly square (sides within 15%) and 8 px or more; overlapping markers make bigger
    or oblong pieces, and the median is the single marker."""
    lab, n = ndimage.label(mask)
    sides = []
    for sl in ndimage.find_objects(lab):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if min(h, w) >= 8 and abs(h - w) <= 0.15 * max(h, w):
            sides.append((max(h, w) - 1) / 2)
    if not sides:
        raise ValueError("no single marker found")
    sides.sort()
    return sides[len(sides) // 2]


def scatter(image, spec):
    """All markers of one colour and kind ('plus' or 'square') in the frame, outside the legend.
    A matched filter of the thin outline at the marker size (from the image) is run on the colour
    mask dilated by 2 px; every local peak of score `min_score` or more, more than `sep` marker
    half-sizes from a stronger one, is a marker. The interval is +- 3 px plus the calibration misfit,
    in value units, on each axis (x is given in the note)."""
    cl = classes(image)
    ax = calibrate(cl["dark"], spec)
    X, Y, fr = ax["x"], ax["y"], ax["frame"]
    leg = legend_box(cl["dark"], fr)
    mask = cl[spec["color"]].copy()
    t, b, l, r = (int(round(v)) for v in fr)
    mask[:t + 3] = False
    mask[b - 2:] = False
    mask[:, :l + 3] = False
    mask[:, r - 2:] = False
    if leg:
        # the legend's own sample marker is a single, clean marker: its size is the marker size
        sample = np.zeros_like(mask)
        sample[leg[0]:leg[1] + 1, leg[2]:leg[3] + 1] = cl[spec["color"]][leg[0]:leg[1] + 1, leg[2]:leg[3] + 1]
        mask[leg[0]:leg[1] + 1, leg[2]:leg[3] + 1] = False
        s = marker_size(sample)
    else:
        s = marker_size(mask)
    dil = ndimage.binary_dilation(mask, iterations=2)
    score = fftconvolve(dil.astype(float), _kernel(spec["kind"], s), mode="same")
    thr = spec.get("min_score", 0.9)
    sep = max(2, int(spec.get("sep", 0.5) * s))
    mx = ndimage.maximum_filter(score, size=2 * sep + 1)
    peaks = np.argwhere((score >= thr) & (score >= mx - 1e-9))
    pts = []
    for (i, j) in sorted(peaks.tolist(), key=lambda p: (-score[p[0], p[1]], p[0], p[1])):
        if all(abs(i - a) > sep or abs(j - c) > sep for a, c, _ in pts):
            pts.append((i, j, float(score[i, j])))
    out = []
    pad = 3
    for i, j, sc in sorted(pts, key=lambda p: (p[1], p[0])):
        x, y = X.value(j), Y.value(i)
        dy = pad * Y.per_px + Y.misfit
        dx = pad * X.per_px + X.misfit
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [int(j), int(i)],
                    "px_lo": int(i - pad), "px_hi": int(i + pad),
                    "note": f"{spec['color']} {spec['kind']} half-size {s:.0f}px score {sc:.2f}; x +- {dx:.3g}"})
    return out
