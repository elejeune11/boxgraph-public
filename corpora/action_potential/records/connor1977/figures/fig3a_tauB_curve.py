# Fig. 3A (p. 87): I_A inactivation time constant tau_B and time to peak t_p vs. Vm, measured points from three
# preparations (circles, squares, triangles), with the Appendix curves drawn through them.
# SET selects the points: "tauB" (those nearer the upper curve, labelled tau_B) or "tp" (nearer the lower
# curve, labelled t_p); or a drawn curve itself, read at the requested Vm: "tauB_curve" or "tp_curve".
# Calibration from the image: the x axis is the long horizontal line at the bottom, the ms axis the long
# vertical line; x ticks (marks above the x axis) every 20 mV, labelled -80, -60, ..., +20 with 0 at the ms
# axis; ms ticks every 0.5 ms, labelled 1, 2, 3 with 0 at the x axis. Markers are the white holes of the
# hollow symbols (area and size window that excludes the letters A, B and P and the axis labels).
import numpy as np
from scipy import ndimage

SET = "tauB_curve"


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


def markers(gray, dark, top, bottom, left, right):
    white = gray > 170
    lab, n = ndimage.label(white)
    H, W = gray.shape
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None or sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == H or sl[1].stop == W:
            continue
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        area = int((lab[sl] == i).sum())
        if not (350 <= area <= 800) or max(h, w) > 36 or min(h, w) < 18:
            continue
        cy, cx = ndimage.center_of_mass(lab[sl] == i)
        cy += sl[0].start
        cx += sl[1].start
        if not (top < cy < bottom and left < cx < right):
            continue
        out.append((cx, cy, 0.5 * max(h, w)))
    return out


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    H, W = dark.shape
    xr = max(range(H // 2, H), key=lambda r: _longest(dark[r, :])[0])
    xax, xw = _center(dark, xr, 0)
    yc = max(range(W), key=lambda c: _longest(dark[:int(xax) - 5, c])[0])
    yax, yw = _center(dark, yc, 1)
    _, (ytop, _) = _longest(dark[:int(xax) - 5, yc])
    xa = int(round(xax))
    # the ms axis may be tilted (scan skew): follow it row by row from the x axis upward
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
    yax = float(np.polyval(line, xax))  # where the ms axis meets the x axis
    # ms ticks: rows where the axis run is much wider than the axis (a tick across it)
    wide = np.zeros(H, bool)
    for r in rr:
        wide[r] = axw + 20 < widths[r] < axw + 90 and r < xax - 30  # a tick, not a curve crossing
    yt = [0.5 * (p + q) for p, q in _runs(wide) if q - p < 20]
    ay, by, yrms, ny = _fit(yt + [xax], xax, 0.5, -np.median(np.diff(sorted(yt))))
    # x ticks: marks just above the x axis, narrow, away from the ms axis
    band = dark[xa - xw // 2 - 22:xa - xw // 2 - 6, :].all(axis=0)
    xt = [0.5 * (p + q) for p, q in _runs(band) if q - p < 20]
    xt = [c for c in xt if abs(c - yax) > 20]
    ax_, bx_, xrms, nx = _fit(xt + [yax], yax, 20.0, np.median(np.diff(sorted(xt))))
    # the scan is slightly rotated: follow the x axis across the columns too, and undo both tilts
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
    ms = markers(gray, dark, ytop, xax - 15, 0, np.polyval(line, 0) - 15)
    # trace the two drawn curves from the left edge of the plot, by continuity (bridging the markers)
    def thin_runs(c):
        col = dark[ytop:xa - 10, c]
        near = [(oy, orr) for ox, oy, orr in ms if abs(ox - c) < orr + 12]
        return [ytop + 0.5 * (p + q) for p, q in _runs(col) if q - p < 60
                and all(abs(ytop + 0.5 * (p + q) - oy) > orr + 12 for oy, orr in near)]

    c_start = 5
    while c_start < W // 4 and len(thin_runs(c_start)) < 2:
        c_start += 1
    starts = thin_runs(c_start)
    traces = []
    cend = int(np.polyval(line, xax)) - 20
    for r0 in (min(starts), max(starts)):  # upper curve, lower curve
        tr = {c_start: r0}
        c = c_start
        while c < cend:
            c += 1
            ks = [k for k in sorted(tr)[-25:]]
            if len(ks) >= 5:
                sl, ic = np.polyfit(ks, [tr[k] for k in ks], 1)
                pred = sl * c + ic
            else:
                pred = tr[ks[-1]]
            gap = c - ks[-1]
            rs = thin_runs(c)
            best = min(rs, key=lambda r: abs(r - pred)) if rs else None
            if best is None or abs(best - pred) > 15 + 0.5 * gap:
                continue  # a marker or a gap: carry the line on by its local slope
            tr[c] = best
        traces.append(tr)

    def curve_row(tr, c):
        ks = np.array(sorted(tr))
        return float(np.interp(c, ks, [tr[k] for k in ks]))

    res = []
    if SET in ("tauB_curve", "tp_curve"):
        # the drawn curve itself (upper: tau_B, lower: t_p) at the requested Vm
        tr = traces[0] if SET == "tauB_curve" else traces[1]
        for v in at:
            c = ax_ + bx_ * v
            for _ in range(2):  # the column at this Vm moves with the row (tilt of the ms axis)
                seen = [k for k in tr if abs(k - c) <= 3]
                if not seen:
                    break
                row = float(np.mean([tr[k] for k in seen]))
                c = ax_ + bx_ * v + (np.polyval(line, row) - np.polyval(line, xax))
            seen = [k for k in tr if abs(k - c) <= 3]
            if not seen:
                res.append({"x": v, "y": None, "note": "the drawn curve is hidden here (a marker on it, or beyond its end)"})
                continue
            row = float(np.mean([tr[k] for k in seen]))
            y = to_val(c, row)[1]
            e_px = 2 * np.sqrt(4.0 ** 2 + yrms ** 2)  # half the line width and the calibration rms
            e = abs(e_px / by)
            res.append({"x": float(v), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                        "px": [float(c), row], "px_lo": row + e_px, "px_hi": row - e_px,
                        "note": f"traced curve; x fit {nx} ticks rms {xrms:.1f} px; y fit {ny} ticks rms {yrms:.1f} px"})
        return res
    for cx, cy, r in ms:
        du = abs(cy - curve_row(traces[0], cx))
        dl = abs(cy - curve_row(traces[1], cx))
        which = "tauB" if du <= dl else "tp"
        if which != SET:
            continue
        x, y = to_val(cx, cy)
        e_px = 2 * np.sqrt(3.0 ** 2 + yrms ** 2)
        e = abs(e_px / by)
        res.append({"x": float(x), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                    "px": [float(cx), float(cy)], "px_lo": float(cy + e_px), "px_hi": float(cy - e_px),
                    "note": f"x fit {nx} ticks rms {xrms:.1f} px; y fit {ny} ticks rms {yrms:.1f} px"})
    res.sort(key=lambda d: d["x"])
    return res
