# Fig. 6 (p. 90): simulated I_A + I_K (uA/cm^2) vs. t (ms) under voltage clamp from a holding potential
# of -100 mV, four steps per panel labelled 20, 0, -20, -40 MV at the right (A: gA = 47.7, B: gA = 33).
# TRACE selects the curve by its order from the top (0: 20 mV, 1: 0 mV, 2: -20 mV, 3: -40 mV); the curves
# do not cross after their first rise, which is where they are read (t >= 1 ms). The code is the same for
# both panels: the readings of panel B use this file on their own crop.
#
# Calibration, from the image: the x axis is the lowest long line, fitted as a line row = g(column) since
# it is drawn slightly slanted in panel B (about 40 px over the plot, while the current axis is upright);
# the current axis is the longest dark column left of the plot. Time: the current axis is t = 0 (the
# curves start on it) and the two long vertical marks standing on the x axis are the labelled 10 and
# 20 ms (they rise to the -40 mV curve and frame it from 10 to 20 ms). Current: the axis carries a mark
# every 100 uA/cm^2 (dots, with longer ticks at the labelled 500, 1000, 1500, 2000) and ends at the top
# at the labelled 2000; the rows where the axis line is wider than itself are fitted as 2000 - 100 k,
# outliers dropped. Both fits' misfits enter each interval.
#
# Reading: at the column of each requested time, the dark runs between 1900 uA/cm^2 (below the axis
# title) and just above the x axis marks are the curves; with exactly four, the TRACE-th from the top is
# read at its centre. Where a printed line has a gap at that column, the nearest column within 10 px
# holding four curves is used and the shift widens the interval; otherwise the time is not read. The step
# labels stand at t > 13 ms, so the requested times stop at 12 ms; the -40 mV curve merges with the frame
# from 10 ms on, so its times stop at 8 ms.
import numpy as np

TRACE = 1


def _runs(m):
    m = np.concatenate([[False], np.asarray(m, bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _longest(m):
    r = _runs(m)
    if not r:
        return 0, (0, 0)
    a, b = max(r, key=lambda t: t[1] - t[0])
    return b - a + 1, (a, b)


def _fit_steps(cands, anchor, anchor_val, step_px, step_val):
    """Fit pixel = a + b*value to candidate marks k steps from the anchor, dropping marks off the grid."""
    cands = np.asarray(sorted(cands), float)
    a, b = anchor - anchor_val * step_px / step_val, step_px / step_val
    for it in range(5):
        k = (cands - a) / b / step_val
        keep = np.abs(k - np.round(k)) < (0.3 if it < 3 else 0.2)
        vals = np.round(k[keep]) * step_val
        vals = np.append(vals, anchor_val)
        px = np.append(cands[keep], anchor)
        b, a = np.polyfit(vals, px, 1)
    rms = float(np.sqrt(np.mean((px - (a + b * vals)) ** 2)))
    return a, b, rms, len(px)


def axis_line(dark):
    """The x axis as a line row = g(col): it may be drawn slightly slanted (Fig. 6B). Start from the lowest
    row band in the lower half with at least half the most ink of any band (the flat -40 mV curve above
    it is as long), follow the thin dark run nearest it column by column, fit a line and drop outliers
    (curves and marks touching the axis)."""
    H, W = dark.shape
    sums = dark.sum(axis=1).astype(float)
    win = np.convolve(sums, np.ones(30), mode="same")
    low = win[H // 2:]
    xr = H // 2 + int(np.max(np.where(low >= 0.5 * low.max())[0]))  # the lowest long line, not a flat curve
    xr -= 15  # the window's centre lies below the line's lower edge when taken as the lowest qualifying row
    cs, rs, ws = [], [], []
    for c in range(0, W, 4):
        runs = [(p, q) for p, q in _runs(dark[xr - 60:xr + 60, c]) if q - p < 40]
        if runs:
            p, q = min(runs, key=lambda t: abs(0.5 * (t[0] + t[1]) - 60))
            cs.append(c)
            rs.append(xr - 60 + 0.5 * (p + q))
            ws.append(q - p + 1)
    cs, rs, ws = np.array(cs, float), np.array(rs, float), np.array(ws, float)
    keep = np.ones(len(cs), bool)
    for _ in range(5):
        k, b0 = np.polyfit(cs[keep], rs[keep], 1)
        keep = np.abs(rs - (k * cs + b0)) < 6
    thick = float(np.median(ws[keep]))
    span = cs[keep]
    return k, b0, thick, float(span.min()), float(span.max())


def calibrate(dark):
    H, W = dark.shape
    k, b0, thick, xc0, xc1 = axis_line(dark)

    def g(c):  # the top edge of the x axis at column c
        return k * c + b0 - 0.5 * thick

    xtop = int(g(W // 2))
    yc = max(range(W // 3), key=lambda c: _longest(dark[:int(g(c)), c])[0])
    xtop = int(g(yc))
    # the top of the axis: climb from the x axis while the axis columns stay dark (the scan breaks the
    # line in places: gaps up to 40 px are bridged)
    band = dark[:xtop, yc - 6:yc + 7].any(axis=1)
    ytop, gap = xtop, 0
    for r in range(xtop - 1, -1, -1):
        if band[r]:
            ytop, gap = r, 0
        else:
            gap += 1
            if gap > 40:
                break
    # the axis line's own width, and the rows where it is wider (dots and ticks)
    widths = {}
    for r in range(ytop, xtop - 10):
        runs = [(p, q) for p, q in _runs(dark[r, max(yc - 40, 0):yc + 40]) if p <= 40 <= q]
        if runs:
            p, q = runs[0]
            widths[r] = (q - p + 1, p + max(yc - 40, 0), q + max(yc - 40, 0))
    w0 = float(np.median([w for w, _, _ in widths.values()]))
    left = float(np.median([p for _, p, _ in widths.values()]))
    right = float(np.median([q for _, _, q in widths.values()]))
    bumps = [r for r, (w, p, q) in widths.items() if w > w0 + 6]
    cands, cur = [], []
    for r in sorted(bumps) + [None]:
        if cur and (r is None or r > cur[-1] + 3):
            if len(cur) < 30:
                cands.append(0.5 * (cur[0] + cur[-1]))
            cur = []
        if r is not None:
            cur.append(r)
    step_px = float(np.median(np.diff(cands)))
    # the labelled 2000 is the mark at the top end of the axis (its centre, if the mark was found there)
    anchor = cands[0] if cands and cands[0] - ytop < 30 else float(ytop)
    ya, yb, yrms, ny = _fit_steps([c for c in cands if c != anchor], anchor, 2000.0, -step_px, 100.0)
    # time: the axis is 0; the long marks standing on the x axis are 10 and 20 ms
    band = np.zeros(W, bool)
    for c in range(int(right) + 100, W):
        band[c] = dark[int(g(c)) - 60:int(g(c)) - 5, c].all()
    longs = [0.5 * (p + q) for p, q in _runs(band) if q - p < 30]
    marks = [(0.5 * (left + right), 0.0)] + [(c, 10.0 * (k + 1)) for k, c in enumerate(sorted(longs)[-2:])]
    px = np.array([m[0] for m in marks])
    vals = np.array([m[1] for m in marks])
    xb, xa = np.polyfit(vals, px, 1)
    xrms = float(np.sqrt(np.mean((px - (xa + xb * vals)) ** 2)))
    return dict(xa=xa, xb=xb, xrms=xrms, nx=len(px), ya=ya, yb=yb, yrms=yrms, ny=ny,
                left=left, right=right, ytop=ytop, xtop=xtop, g=g, slant=k, yt=cands, xt=marks)


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    cal = calibrate(dark)
    e_cal = np.hypot(cal["xrms"], cal["yrms"])
    res = []
    # the axis title stands at the top, above 1900 uA/cm^2, where no curve is drawn
    r_top = int(cal["ya"] + cal["yb"] * 1900.0)
    def curves(c):
        col = dark[r_top:int(cal["g"](c)) - 40, c]  # above the marks standing on the x axis
        return [(r_top + p, r_top + q) for p, q in _runs(col) if 8 <= q - p < 120]

    for t in at:
        c0 = int(round(cal["xa"] + cal["xb"] * t))
        # a curve may be broken (dashed in print) exactly here: look up to 10 px either side
        for k in [0, -1, 1, -2, 2, -3, 3, -4, 4, -5, 5, -6, 6, -7, 7, -8, 8, -9, 9, -10, 10]:
            runs = curves(c0 + k)
            if len(runs) == 4:
                break
        c = c0 + k
        if len(runs) != 4:
            res.append({"x": float(t), "y": None, "px": [float(c0), float(cal["xtop"])],
                        "note": f"{len(runs)} dark runs in this column instead of the four curves"})
            continue
        p, q = runs[TRACE]
        r = 0.5 * (p + q)
        y = (r - cal["ya"]) / cal["yb"]
        e_px = 2 * np.sqrt((0.25 * (q - p + 1)) ** 2 + e_cal ** 2) + abs(k)
        e = abs(e_px / cal["yb"])
        res.append({"x": float(t), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                    "px": [float(c), float(r)], "px_lo": float(r + e_px), "px_hi": float(r - e_px),
                    "note": f"line {q - p + 1} px{f', read {k} px aside (gap in the line)' if k else ''}; x fit {cal['nx']} marks rms {cal['xrms']:.1f} px, "
                            f"y fit {cal['ny']} marks rms {cal['yrms']:.1f} px"})
    return res
