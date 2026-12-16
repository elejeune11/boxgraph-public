# Fig. 10 (p. 94): ion currents along the model trajectory vs. time. Upper panel I_K, I_Na, I_L; lower panel
# I_A; "Ordinate scales are the same in upper and lower panels". This file reads the curve set below.
# Calibration from the image (the crop holds both panels):
# - The two current axes are the two long vertical lines at the left (upper panel first). The printed lines
#   lean (the spike line leans the same way), so each axis is fitted as a line col = f(row), and the lean is
#   taken as a shear of the whole figure: a time column is measured along that lean.
# - Current ticks are marks to the right of each axis, labelled every 10 uA/cm2 (upper: 20 ... -20, lower:
#   20 ... -10). The 0 of each panel is its long horizontal line (the lower panel's time axis; the upper
#   panel's dotted 0 line), ticks are numbered from it, and the scale is fitted through them.
# - Time: the long marks above the lower time axis, labelled 200, 400, 600, 800 ms, and the current axis as 0.
# The curve is traced by continuity from a seed time (SEED_T), picked on the given side of the panel's 0
# line as the line nearest to it or farthest from it; long vertical runs (the spike) are skipped. I_Na runs
# inside the 0 line's thickness for most of the time, and is read only where it is apart from it.
import numpy as np

CURVE = "I_Na"
PANEL = 0          # 0: upper panel, 1: lower panel
SEED_T = (350.0, 750.0)  # ms, before and after the spike
SIDE = "below"     # side of the panel's 0 line
PICK = "nearest"   # "nearest" or "farthest" from the 0 line (I_L and the I_Na label lie farther)


def _runs(m):
    m = np.concatenate([[False], m, [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _fit(cands, labels):
    A = np.vstack([np.ones(len(labels)), labels]).T
    (a, b), *_ = np.linalg.lstsq(A, np.asarray(cands, float), rcond=None)
    rms = float(np.sqrt(np.mean((np.asarray(cands) - (a + b * np.asarray(labels))) ** 2)))
    return a, b, rms


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    H, W = dark.shape
    # current axes: the column of the left quarter with most dark pixels, then its two long runs
    left = dark[:, :W // 4]
    ac = int(np.argmax(left.sum(axis=0)))
    near_axis = dark[:, max(ac - 40, 0):ac + 41].any(axis=1)
    rr_ = _runs(near_axis)
    for (p1, q1), (p2, q2) in zip(rr_[:-1], rr_[1:]):
        if p2 - q1 < 40:  # bridge small breaks in the printed axis
            near_axis[q1:p2 + 1] = True
    axes = sorted(sorted(_runs(near_axis), key=lambda t: t[1] - t[0])[-2:])
    r_top, r_bot = axes[PANEL]
    # the axis line, row by row: the dark run nearest the previous centre
    rows, cols = [], []
    guess = ac
    for r in range(r_top + 10, r_bot - 10, 4):
        rs = [(p, q) for p, q in _runs(dark[r, :W // 4]) if p - 30 <= guess <= q + 30]
        if not rs:
            continue
        p, q = min(rs, key=lambda t: abs(0.5 * (t[0] + t[1]) - guess))
        if q - p < 60:
            rows.append(r)
            cols.append(0.5 * (p + q))
            guess = 0.5 * (p + q)
    rows, cols = np.array(rows, float), np.array(cols, float)
    lean = np.polyfit(rows, cols, 1)
    ok = np.abs(cols - np.polyval(lean, rows)) < 6
    lean = np.polyfit(rows[ok], cols[ok], 1)  # axis col = lean(row)
    axw = float(np.median([q - p + 1 for r in rows[ok][::10].astype(int)
                           for p, q in _runs(dark[r, :W // 4]) if p <= np.polyval(lean, r) <= q]))
    # the panel's 0 line: the row (inside the panel) with most dark pixels right of the axis
    c_ax = int(np.polyval(lean, 0.5 * (r_top + r_bot)))
    span = dark[r_top:r_bot + 1, c_ax + 200:]
    r0 = r_top + int(np.argmax(span.sum(axis=1)))
    prof = dark[max(r0 - 40, 0):r0 + 41, c_ax + 200:].sum(axis=1)
    sel = np.where(prof >= 0.5 * prof.max())[0] + max(r0 - 40, 0)
    zero_row, zero_w = 0.5 * (sel.min() + sel.max()), sel.max() - sel.min() + 1
    # current ticks: rows where a band right of the axis is wholly dark, as thin runs
    marks = []
    for r in range(r_top, r_bot + 1):
        c = int(round(np.polyval(lean, r)))
        h = int(axw // 2)
        if dark[r, c + h + 15: c + h + 70].all():
            marks.append(r)
    m = np.zeros(H, bool)
    m[marks] = True
    ticks = [0.5 * (p + q) for p, q in _runs(m) if q - p < 35 and abs(0.5 * (p + q) - zero_row) > 3 * zero_w]
    ticks = np.array(ticks)
    dd = np.diff(np.sort(np.concatenate([ticks, [zero_row]])))
    # one tick step: the typical gap among the larger ones (a tick may be missing where a curve lies on it,
    # and a curve leaving the axis may add a false mark, which then falls off the grid)
    sp = float(np.median(dd[dd > 0.5 * dd.max()]))
    k = np.round((ticks - zero_row) / sp)
    good = np.abs(ticks - zero_row - k * sp) < 0.15 * sp
    lab = np.concatenate([[0.0], -10.0 * k[good]])
    rowsfit = np.concatenate([[zero_row], ticks[good]])
    ay, by, yrms = _fit(rowsfit, lab)  # row = ay + by * current
    ny = int(good.sum())
    # time: the lower panel's axis and its long marks
    lr_top, lr_bot = axes[1]
    seg = dark[lr_top:lr_bot + 1, W // 4:]
    xr = lr_top + int(np.argmax(seg.sum(axis=1)))
    prof = dark[xr - 40:xr + 41, W // 4:].sum(axis=1)
    sel = np.where(prof >= 0.5 * prof.max())[0] + xr - 40
    xax, xw = 0.5 * (sel.min() + sel.max()), sel.max() - sel.min() + 1
    band = dark[int(xax - xw / 2 - 55):int(xax - xw / 2 - 15), :].all(axis=0)
    tcols = [0.5 * (p + q) for p, q in _runs(band) if q - p < 40 and p > W // 4]
    # the lean of the lower axis gives the time origin at the time axis' row
    rows_l, cols_l = [], []
    for r in range(lr_top + 10, lr_bot - 10, 4):
        rs = [(p, q) for p, q in _runs(dark[r, :W // 4]) if q - p < 60]
        if rs:
            p, q = min(rs, key=lambda t: abs(0.5 * (t[0] + t[1]) - ac))
            rows_l.append(r)
            cols_l.append(0.5 * (p + q))
    lean_l = np.polyfit(rows_l, cols_l, 1)
    t0col = float(np.polyval(lean_l, xax))
    tlab = [200.0 * (i + 1) for i in range(len(tcols))]
    ax_, bx_, xrms = _fit([t0col] + tcols, [0.0] + tlab)  # col (at the time axis row) = ax_ + bx_ * t
    nx = len(tcols)
    shear = lean[0]  # columns per row

    def col_at(t, r):
        return ax_ + bx_ * t + shear * (r - xax)

    lim_lo, lim_hi = r_top + 20, r_bot - 20

    def runs_at(c):
        out = []
        for p, q in _runs(dark[:, int(c)]):
            if p < lim_lo or q > lim_hi or q - p > 80:
                continue
            ctr = 0.5 * (p + q)
            if abs(ctr - zero_row) < zero_w:
                continue
            out.append(ctr)
        return out

    def side_ok(r):
        return (r < zero_row) == (SIDE == "above")

    track = {}
    key = (lambda r: abs(r - zero_row))
    starts = []
    for st in SEED_T:  # one seed before the spike and one after it
        c0 = int(round(col_at(st, zero_row)))
        cand = [r for r in runs_at(c0) if side_ok(r)]
        r0 = min(cand, key=key) if PICK == "nearest" else max(cand, key=key)
        track[c0] = r0
        starts += [(c0, r0, +1), (c0, r0, -1)]
    for c0, r0, direction in starts:
        hist = [(c0, r0)]
        c, lost = c0, 0
        while 0 < c + direction < W - 1 and lost < 150:
            c += direction
            if c < np.polyval(lean, hist[-1][1]) + axw:
                break
            if len(hist) >= 10:
                hc = np.array(hist[-30:], float)
                pred = float(np.polyval(np.polyfit(hc[:, 0], hc[:, 1], 1), c))
            else:
                pred = hist[-1][1]
            rs = [r for r in runs_at(c) if side_ok(r)]
            best = min(rs, key=lambda r: abs(r - pred)) if rs else None
            if best is None or abs(best - pred) > 10 + 0.05 * lost:
                lost += 1
                continue
            lost = 0
            track[c] = best
            hist.append((c, best))
    tc = np.array(sorted(track), float)
    tr = np.array([track[int(c)] for c in tc])
    half_w = 0.5 * float(np.median([q - p + 1 for c in tc[::40].astype(int)
                                     for p, q in _runs(dark[:, c]) if p <= track[c] <= q]))
    res = []
    for v in at:
        r = zero_row
        for _ in range(4):
            c = col_at(v, r)
            i = int(np.argmin(np.abs(tc - c)))
            r = tr[i]
        if abs(tc[i] - c) > 3:
            res.append({"x": v, "y": None, "note": "curve not traced at this time (spike, label or end)"})
            continue
        near = np.abs(tc - tc[i]) <= 20
        slope = float(np.polyfit(tc[near], tr[near], 1)[0]) if near.sum() > 3 else 0.0
        e_px = 2 * np.sqrt(half_w ** 2 + yrms ** 2 + (slope * xrms) ** 2)
        y = (r - ay) / by
        e = abs(e_px / by)
        res.append({"x": v, "y": float(y), "lo": float(y - e), "hi": float(y + e), "px": [float(tc[i]), float(r)],
                    "px_lo": float(r + e_px), "px_hi": float(r - e_px),
                    "note": f"{CURVE}; current fit {ny} ticks + 0 line rms {yrms:.1f} px; time fit {nx} marks rms {xrms:.1f} px; lean {shear:.4f} col/row"})
    return res
