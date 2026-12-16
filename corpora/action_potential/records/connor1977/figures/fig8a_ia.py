# Fig. 8 (p. 92): steady-state membrane currents of the five-branch model vs. Vm.
# PANEL "B": the I_total curve of Fig. 8B. PANEL "A": the I_A curve of Fig. 8A.
# Calibration from the image: the y axis is the longest vertical dark line at the left, the x axis the
# longest horizontal one; y ticks are short marks across the y axis, labelled (as printed) ... -20, 0, 20,
# 40 uA/cm2 with 0 on the x axis; x ticks are marks across the x axis, labelled (Fig. 8B) -70, -60, ...,
# -20 mV, the right end of the x axis carrying the -20 tick. Fig. 8A is "plotted to same scale" and carries
# the same unlabelled ticks.
# The curve is traced column by column by continuity (B: the lowest curve above the x axis; A: from the top
# of the I_A hump, which is the highest dark line above the axis at the column nearest -62 mV).
import numpy as np

PANEL = "A"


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


def _center(prof_idx):
    return 0.5 * (prof_idx.min() + prof_idx.max())


def _line_center(dark, idx, axis):
    lo = max(idx - 15, 0)
    prof = dark[lo:idx + 16, :].sum(axis=1) if axis == 0 else dark[:, lo:idx + 16].sum(axis=0)
    rows = np.arange(lo, lo + len(prof))
    sel = rows[prof >= 0.5 * prof.max()]
    return 0.5 * (sel.min() + sel.max()), sel.max() - sel.min() + 1


def _grid(cands, origin_px, origin_val, step_val, guess_px, sign):
    cands = np.asarray(sorted(cands), float)
    a, b = origin_px, sign * guess_px
    keep = np.ones(len(cands), bool)
    for it in range(6):
        k = (cands - a) / b
        keep = np.abs(k - np.round(k)) < 0.25
        if it >= 3:
            keep &= np.abs(cands - (a + b * np.round(k))) < 6.0
        kk = np.round(k[keep])
        A = np.vstack([np.ones_like(kk), kk]).T
        (a, b), *_ = np.linalg.lstsq(A, cands[keep], rcond=None)
    rms = float(np.sqrt(np.mean((cands[keep] - (a + b * kk)) ** 2)))
    # pixel = a + b*k with value = origin_val + k*step  ->  pixel = a' + b' * value
    bp = b / step_val
    ap = a - bp * origin_val
    return ap, bp, rms, int(keep.sum())


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    H, W = dark.shape
    # axes
    xr = max(range(H // 4, H), key=lambda r: _longest(dark[r, :])[0])
    xax, xw = _line_center(dark, xr, 0)
    _, (xl, xrend) = _longest(dark[xr, :])
    yc = max(range(W // 3), key=lambda c: _longest(dark[:, c])[0])
    yax, yw = _line_center(dark, yc, 1)
    _, (ytop, ybot) = _longest(dark[:, yc])
    xa, ya = int(round(xax)), int(round(yax))
    # y ticks: marks to the right of the y axis, within the y axis' own extent
    band = dark[:, ya + int(yw) // 2 + 4: ya + int(yw) // 2 + 16].all(axis=1)
    yt = [0.5 * (p + q) for p, q in _runs(band) if q - p < 20 and ytop <= p <= ybot]
    yt = [r for r in yt if abs(r - xax) > 3 * xw]
    ay, by, yrms, ny = _grid(yt + [xax], xax, 0.0, 20.0, abs(yt[0] - yt[1]) if len(yt) > 1 else 300, -1)
    # x ticks: marks just below the x axis
    bandx = dark[xa + int(xw) // 2 + 4: xa + int(xw) // 2 + 14, :].all(axis=0)
    xt = [0.5 * (p + q) for p, q in _runs(bandx) if q - p < 25 and p > ya + 20]
    right = float(xrend)  # the right end of the x axis carries the -20 mV tick
    # spacing: the one that puts most tick candidates on a grid ending at the right end (curves that
    # cross the axis also leave marks below it; they fall off the grid)
    xa_arr = np.asarray(xt, float)

    def score(s):
        k = np.round((right - xa_arr) / s)
        ok = (k >= 1) & (k <= 5) & (np.abs(right - k * s - xa_arr) < 6)
        return ok.sum() - 0.001 * s

    sp = max(np.arange(150.0, 450.0, 0.5), key=score)
    ax_, bx_, xrms, nx = _grid(xt + [right], right, -20.0, -10.0, sp, -1)  # k counts leftward, -10 mV each

    def col_of(v):
        return ax_ + bx_ * v

    def val_y(r):
        return (r - ay) / by

    lim_top = ytop + 5
    excl = 2 * xw  # rows of the x axis line

    def runs_at(c):
        c = int(round(c))
        col = dark[:, max(c - 1, 0):c + 2].any(axis=1)
        out = []
        for p, q in _runs(col):
            if q < lim_top or q - p > 60:
                continue
            if abs(0.5 * (p + q) - xax) < excl:
                continue
            out.append(0.5 * (p + q))
        return out

    # trace by continuity
    if PANEL == "B":
        c0 = col_of(-50.0)
        cand = [r for r in runs_at(c0) if r < xax]
        r0 = max(cand)  # lowest curve above the x axis
    else:
        c0 = col_of(-62.0)
        cand = [r for r in runs_at(c0) if r < xax]
        r0 = min(cand)  # top of the I_A hump
    track = {int(round(c0)): r0}
    for direction in (+1, -1):
        prev, prev2 = r0, r0
        c = int(round(c0))
        lost = 0
        while ya + 10 < c + direction < W - 5 and lost < 40:
            c += direction
            pred = prev + (prev - prev2)
            rs = runs_at(c)
            if not rs:
                lost += 1
                continue
            best = min(rs, key=lambda r: abs(r - pred))
            if abs(best - pred) > 25:
                lost += 1
                continue
            lost = 0
            track[c] = best
            prev2, prev = prev, best
    res = []
    for v in at:
        c = int(round(col_of(v)))
        near = [k for k in track if abs(k - c) <= 2]
        if not near:
            res.append({"x": v, "y": None, "note": "curve not traced at this column (crossing, label or end)"})
            continue
        r = float(np.mean([track[k] for k in near]))
        y = val_y(r)
        # 95% interval: half the line width (5 px), the y calibration rms, and the x calibration rms
        # carried through the local slope, doubled
        rs_ = [track[k] for k in sorted(track) if abs(k - c) <= 15]
        slope = (rs_[-1] - rs_[0]) / 30.0 if len(rs_) > 1 else 0.0
        e_px = 2 * np.sqrt(5.0 ** 2 + yrms ** 2 + (slope * xrms) ** 2)
        e = abs(e_px / by)
        res.append({"x": v, "y": float(y), "lo": float(y - e), "hi": float(y + e), "px": [float(c), r],
                    "px_lo": r + e_px, "px_hi": r - e_px,
                    "note": f"y fit rms {yrms:.1f} px ({ny} marks), x fit rms {xrms:.1f} px ({nx} ticks)"})
    return res
