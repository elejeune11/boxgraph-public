# Fig. 5 (p. 89): the drawn squid-axon curves of tau_n vs. Vm at 18 degC. This file reads the curve named in
# CURVE: "upper" (labelled 2 x tau_N) or "lower" (labelled tau_N).
# Calibration from the image, as in fig5_taun.py: the x axis is the long horizontal line at the bottom, the
# tau axis the long vertical line at Vm = 0 (followed row by row, the scan being slightly rotated); x ticks
# (marks above the x axis) every 20 mV, labelled -80, ..., +40 with 0 at the tau axis; tau ticks every 0.5 ms,
# the topmost labelled 3 (then 2 and 1 at every second tick).
# The curve: in each column, dark runs no longer than a steep stretch of line (longer runs are the tau axis);
# traced by continuity from a seed column near -70 mV, where the two curves are the only lines in the plot
# (upper: the higher one; lower: the lower one), each step predicted by a straight line through the last 80
# traced columns and accepted within 7 px (widening slowly across a gap), so the symbols lying on the upper
# curve and the tau axis are bridged rather than followed.
import numpy as np

CURVE = "lower"


def _runs(m):
    m = np.concatenate([[False], m, [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _longest(m):
    r = _runs(m)
    if not r:
        return 0, (0, 0)
    a, b = max(r, key=lambda t: t[1] - t[0])
    return b - a + 1, (a, b)


def _center(dark, idx, axis):
    lo = max(idx - 15, 0)
    prof = dark[lo:idx + 16, :].sum(axis=1) if axis == 0 else dark[:, lo:idx + 16].sum(axis=0)
    rows = np.arange(lo, lo + len(prof))
    sel = rows[prof >= 0.5 * prof.max()]
    return 0.5 * (sel.min() + sel.max()), int(sel.max() - sel.min() + 1)


def _fit(cands, origin, step, guess):
    cands = np.asarray(cands, float)
    a, b = float(origin), float(guess)
    for it in range(6):
        k = (cands - a) / b
        keep = np.abs(k - np.round(k)) < 0.25
        if it >= 3:
            keep &= np.abs(cands - (a + b * np.round(k))) < 6
        kk = np.round(k[keep])
        A = np.vstack([np.ones_like(kk), kk]).T
        (a, b), *_ = np.linalg.lstsq(A, cands[keep], rcond=None)
    rms = float(np.sqrt(np.mean((cands[keep] - (a + b * kk)) ** 2)))
    return a, b / step, rms, int(keep.sum())  # pixel = a + (b/step) * value


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    H, W = dark.shape
    xr = max(range(H // 2, H), key=lambda r: _longest(dark[r, :])[0])
    xax, xw = _center(dark, xr, 0)
    yc = max(range(W), key=lambda c: _longest(dark[:int(xax) - 5, c])[0])
    yax, yw = _center(dark, yc, 1)
    xa = int(round(xax))
    centers, widths = {}, {}
    guess = yax
    for r in range(xa - 20, 0, -1):
        runs = [(p, q) for p, q in _runs(dark[r, :]) if p - 15 <= guess <= q + 15]
        if not runs:
            if r < xa - 200:
                break
            continue
        p, q = min(runs, key=lambda t: abs(0.5 * (t[0] + t[1]) - guess))
        centers[r], widths[r] = 0.5 * (p + q), q - p + 1
        if q - p + 1 < 25:
            guess = 0.5 * (p + q)
    rr = np.array(sorted(centers))
    ytop = int(rr.min())
    narrow = np.array([widths[r] < 25 for r in rr])
    line = np.polyfit(rr[narrow], np.array([centers[r] for r in rr])[narrow], 1)  # col = f(row)
    axw = float(np.median([widths[r] for r in rr[narrow]]))
    yax = float(np.polyval(line, xax))
    wide = np.zeros(H, bool)
    for r in rr:
        wide[r] = axw + 20 < widths[r] < axw + 90 and r < xax - 30
    yt = [0.5 * (p + q) for p, q in _runs(wide) if q - p < 20]
    top_tick = min(yt)
    dd = np.diff(sorted(yt))
    ay, by, yrms, ny = _fit(yt, top_tick, -0.5, float(np.median(dd[dd > 0.5 * dd.max()])))
    ay = ay - by * 3.0  # the topmost tick is labelled 3 ms: pixel = ay + by*value
    band = dark[xa - xw // 2 - 22:xa - xw // 2 - 6, :].all(axis=0)
    xt = [0.5 * (p + q) for p, q in _runs(band) if q - p < 20]
    xt = [c for c in xt if abs(c - yax) > 20]
    ax_, bx_, xrms, nx = _fit(xt + [yax], yax, 20.0, np.median(np.diff(sorted(xt))))
    xs, ys = [], []
    for c in range(0, W, 8):
        runs = [(p, q) for p, q in _runs(dark[xa - 25:xa + 26, c]) if q - p + 1 <= xw + 4]
        if runs:
            p, q = min(runs, key=lambda t: abs(0.5 * (t[0] + t[1]) - 25))
            xs.append(c)
            ys.append(xa - 25 + 0.5 * (p + q))
    xs, ys = np.array(xs, float), np.array(ys, float)
    xline = np.polyfit(xs, ys, 1)
    ok = np.abs(ys - np.polyval(xline, xs)) < 4
    xline = np.polyfit(xs[ok], ys[ok], 1)  # row = g(col)

    def to_val(c, r):
        r0 = r - (np.polyval(xline, c) - np.polyval(xline, yax))
        c0 = c - (np.polyval(line, r) - np.polyval(line, xax))
        return (c0 - ax_) / bx_, (r0 - ay) / by

    # the curve
    top, bottom = ytop + 5, xax - 40

    def runs_at(c):
        out = []
        for p, q in _runs(dark[:, c]):
            if p < top or q > bottom or q - p > 45:
                continue
            out.append(0.5 * (p + q))
        return out

    c0 = int(round(ax_ + bx_ * -70.0))
    cand = runs_at(c0)
    r0 = min(cand) if CURVE == "upper" else max(cand)
    track = {c0: r0}
    for direction in (+1, -1):
        hist = [(c0, r0)]
        c = c0
        lost = 0
        while 2 < c + direction < W - 2 and lost < 260:
            c += direction
            if len(hist) >= 12:
                hc = np.array(hist[-80:], float)
                pred = float(np.polyval(np.polyfit(hc[:, 0], hc[:, 1], 1), c))
            else:
                pred = hist[-1][1]
            rs = runs_at(c)
            if not rs:
                lost += 1
                continue
            best = min(rs, key=lambda r: abs(r - pred))
            if abs(best - pred) > 7 + 0.05 * lost:
                lost += 1
                continue
            lost = 0
            track[c] = best
            hist.append((c, best))
    cols = np.array(sorted(track), float)
    rows = np.array([track[int(c)] for c in cols])
    vals = np.array([to_val(c, r) for c, r in zip(cols, rows)])
    # the line's thickness, from the traced runs' typical length in flat stretches
    half_w = 0.5 * float(np.median([q - p + 1 for c in cols[::25].astype(int)
                                     for p, q in _runs(dark[:, c]) if abs(0.5 * (p + q) - track[c]) < 2]))
    res = []
    for v in at:
        i = int(np.argmin(np.abs(vals[:, 0] - v)))
        if abs(vals[i, 0] - v) > abs(1.0 / bx_) * 2:
            res.append({"x": v, "y": None, "note": "curve not traced at this column (axis, symbol or end)"})
            continue
        # local slope (px per px) for carrying the x calibration misfit
        near = np.abs(cols - cols[i]) <= 15
        slope = float(np.polyfit(cols[near], rows[near], 1)[0]) if near.sum() > 3 else 0.0
        e_px = 2 * np.sqrt(half_w ** 2 + yrms ** 2 + (slope * xrms) ** 2)
        y = float(vals[i, 1])
        e = abs(e_px / by)
        res.append({"x": v, "y": y, "lo": y - e, "hi": y + e, "px": [float(cols[i]), float(rows[i])],
                    "px_lo": float(rows[i] + e_px), "px_hi": float(rows[i] - e_px),
                    "note": f"{CURVE} curve; x fit {nx} ticks rms {xrms:.1f} px; y fit {ny} ticks rms {yrms:.1f} px"})
    return res
