# Fig. 1 (p. 84): steady-state m_oo and h_oo of the crab Na conductance system, measured points of three
# preparations each (A: Callinectes, B: Cancer), with the squid curves drawn through them.
# PANEL selects the panel ("A" or "B"), SET the points: "h" (the falling branch) or "m" (the rising branch).
#
# Calibration, from the image: the x axis is the longest dark row in the lower half, the value axis the
# longest dark column. Ticks point into the plot: x ticks are short vertical marks standing on the x axis,
# value ticks short horizontal marks leaving the value axis. The value ticks are 0.1, ..., 0.9 from the
# bottom (labelled), the x axis is 0; the x ticks are labelled every 20 mV: in A the five ticks are
# -80, -60, -40, -20, 0, in B the eleven ticks run -90 to +10 in steps of 10 (labels at -80, ..., 0).
# Both axes are fitted by least squares; the misfit enters each interval.
#
# Markers: the holes of open symbols are filled (small white regions closed on all sides), then the
# symbols are what survives a morphological opening wider than the drawn lines (radius 9 px in A, 15 px
# in B, whose lines are thicker). Blobs of merged symbols are split at the local maxima of their distance
# transform. Text in the plot is excluded: the letters h and m are tall thin-stroke components enclosing
# nothing, and anything within 260 px beside them (their subscript oo and arrow) is dropped. A symbol is
# "filled" when the inner part of it is at least 85% ink in the unfilled image.
# Not read: symbols that merge with the drawn curves where these are thick or converge (the blob then
# exceeds 260 px), and a partly printed symbol too small to survive the opening.
#
# Which branch a point belongs to:
#   B: the caption's symbols differ by fill: the filled symbols lie on the falling (h_oo) branch and the
#      open symbols on the rising (m_oo) branch throughout the panel, so fill decides.
#   A: the three preparations use mixed symbols on both branches, so position decides. Above the height
#      where the two branches cross, points left of the crossing are h_oo and right of it m_oo; below it the
#      branches swap sides. Points within AMBIG_MV of the crossing below AMBIG_Y cannot be told apart and
#      are not read (reported with y None).
import numpy as np
from scipy import ndimage

PANEL = "B"
SET = "m"

AMBIG_MV = 2.5
AMBIG_Y = 0.45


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


def _disk(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return yy ** 2 + xx ** 2 <= r * r


def _lsq(px, vals):
    px, vals = np.asarray(px, float), np.asarray(vals, float)
    b, a = np.polyfit(vals, px, 1)  # pixel = a + b * value
    rms = float(np.sqrt(np.mean((px - (a + b * vals)) ** 2)))
    return a, b, rms


def _group(cols, gap=15):
    out, cur = [], []
    for c in sorted(cols) + [None]:
        if cur and (c is None or c > cur[-1] + gap):
            out.append((cur[0], cur[-1]))
            cur = []
        if c is not None:
            cur.append(c)
    return out


def calibrate(dark):
    H, W = dark.shape
    xr = max(range(H // 2, H), key=lambda r: _longest(dark[r, :])[0])
    _, (xc0, xc1) = _longest(dark[xr, :])
    rows = [r for r in range(xr - 40, xr + 40) if _longest(dark[r, xc0:xc1])[0] > 0.8 * (xc1 - xc0)]
    xtop, xbot = min(rows), max(rows)
    yc = max(range(W // 3), key=lambda c: _longest(dark[:xtop, c])[0])
    _, (yr0, yr1) = _longest(dark[:xtop, yc])
    cols = [c for c in range(max(yc - 40, 0), yc + 40) if _longest(dark[yr0:xtop, c])[0] > 0.8 * (xtop - yr0)]
    yleft, yright = min(cols), max(cols)
    # x ticks: columns dark over a band standing on the x axis, in narrow groups
    band = dark[xtop - 36:xtop - 8, :].all(axis=0)
    band[:yright + 20] = False
    xt = [0.5 * (p + q) for p, q in _group(np.where(band)[0]) if q - p < 30]
    # keep the evenly spaced set: drop candidates off the median spacing
    xt = sorted(xt)
    step = np.median(np.diff(xt))
    keep = [xt[0]]
    for c in xt[1:]:
        k = round((c - keep[0]) / step)
        if k >= 1 and abs(c - (keep[0] + k * step)) < 0.15 * step and abs(c - keep[-1]) > 0.5 * step:
            keep.append(c)
    xt = keep
    if PANEL == "A":
        xv = [-80 + 20 * round((c - xt[0]) / step) for c in xt]
    else:
        xv = [-90 + 10 * round((c - xt[0]) / step) for c in xt]
    # value ticks: rows dark over a band leaving the value axis, the run ending soon after
    yt = []
    for r in range(yr0 + 20, xtop - 20):
        seg = dark[r, yright + 1:yright + 160]
        n, (p, q) = _longest(seg)
        if p <= 2 and 30 <= n <= 90:
            yt.append(r)
    yt = [0.5 * (p + q) for p, q in _group(yt) if q - p < 40]
    yt = sorted(yt, reverse=True)  # from the bottom
    ys = np.median(np.diff(yt))
    yv = [round(0.1 * round((r - (xtop + xbot) / 2) / ys), 1) for r in yt]
    xa, xb, xrms = _lsq(xt, xv)
    ya, yb, yrms = _lsq(yt + [(xtop + xbot) / 2], yv + [0.0])
    box = (yright + 10, yr0 - 10, xc1, xtop - 4)
    return dict(xa=xa, xb=xb, xrms=xrms, nx=len(xt), ya=ya, yb=yb, yrms=yrms, ny=len(yt) + 1, box=box,
                xtop=xtop, xbot=xbot, xt=list(zip(xt, xv)), yt=list(zip(yt, yv)))


def markers(dark, box, line_r):
    c0, r0, c1, r1 = box
    H, W = dark.shape
    inside = np.zeros_like(dark)
    inside[max(r0, 0):r1 + 40, c0:c1] = True
    # text: tall components of moderate width (the letters h and m), not touching the drawn curves
    lab, n = ndimage.label(dark)
    letters = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        comp = lab[sl] == i
        fill = comp.sum() / (h * w)
        # letters (h, m) are thin strokes enclosing nothing; clusters of symbols are dense or have holes
        closed = int(ndimage.binary_fill_holes(comp).sum() - comp.sum())
        if (75 <= h <= 160 and 40 <= w <= 160 and fill < 0.5 and closed < 50 and inside[sl].any()
                and sl[1].start > c0 + 60):
            letters.append((sl[1].start, sl[1].stop, sl[0].start, sl[0].stop))

    def near_text(cx, cy):
        return any(a - 260 <= cx <= b + 260 and t - 10 <= cy <= bt + 30 for a, b, t, bt in letters)

    # fill the holes of open symbols (small white regions closed on all sides)
    solid = dark.copy()
    wl, nw = ndimage.label(~dark)
    for i, sl in enumerate(ndimage.find_objects(wl), start=1):
        if sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == H or sl[1].stop == W:
            continue
        reg = wl[sl] == i
        if reg.sum() <= 2500:
            solid[sl][reg] = True
    # symbols: what survives an opening wider than the drawn lines, within the plot
    op = ndimage.binary_opening(solid, structure=_disk(line_r)) & inside
    ol, no = ndimage.label(op)
    found = []
    for i, sl in enumerate(ndimage.find_objects(ol), start=1):
        blob = ol[sl] == i
        h, w = blob.shape
        if blob.sum() < 0.8 * np.pi * line_r ** 2 or max(h, w) > 260:
            continue
        dt = ndimage.distance_transform_edt(blob)
        peak = dt.max()
        # split merged symbols at the local maxima of the distance transform
        pk = (dt == ndimage.maximum_filter(dt, size=max(int(1.2 * line_r), 3))) & (dt > max(line_r + 1, 0.45 * peak))
        pl, npk = ndimage.label(pk)
        cents = sorted(ndimage.center_of_mass(pk, pl, range(1, npk + 1)),
                       key=lambda p: -dt[int(round(p[0])), int(round(p[1]))])
        kept = []
        for cy, cx in cents:
            if all(np.hypot(cy - my, cx - mx) > 1.6 * line_r + 8 for my, mx in kept):
                kept.append((cy, cx))
        for cy, cx in kept:
            gy, gx = cy + sl[0].start, cx + sl[1].start
            if near_text(gx, gy) or gx < c0 + 25:  # text, or the corner where a curve leaves the axis
                continue
            rad = float(dt[int(round(cy)), int(round(cx))])
            if gy > r1 - 50 and rad < 1.6 * line_r:  # a tick and curves meeting at the x axis, not a symbol
                continue
            # filled or open: share of ink in the unfilled image within the inner part of the symbol
            rr = max(int(0.6 * rad), 3)
            win = dark[int(gy) - rr:int(gy) + rr + 1, int(gx) - rr:int(gx) + rr + 1]
            frac = float(win[_disk(rr)[:win.shape[0], :win.shape[1]]].mean())
            found.append((gx, gy, rad, len(kept), frac))
    return found, letters


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    cal = calibrate(dark)
    line_r = 9 if PANEL == "A" else 15
    found, letters = markers(dark, cal["box"], line_r)
    pts = [(gx, gy, "filled" if frac > 0.85 else "open", nm) for gx, gy, rad, nm, frac in found]

    def to_val(c, r):
        return (c - cal["xa"]) / cal["xb"], (r - cal["ya"]) / cal["yb"]

    # where the branches cross (A): taken as where the drawn falling curve meets the upper rising curve
    vals = [(to_val(c, r), c, r, kind, nm) for c, r, kind, nm in pts]
    if PANEL == "A":
        xc, yc = _crossing(dark, cal, to_val)
    res = []
    e_cal = np.hypot(cal["xrms"], cal["yrms"])
    for (x, y), c, r, kind, nm in sorted(vals):
        if PANEL == "B":
            which = "h" if kind == "filled" else "m"
            amb = False
        else:
            if y >= yc:
                which = "h" if x < xc else "m"
            else:
                which = "m" if x < xc else "h"
            amb = y < AMBIG_Y and abs(x - xc) < AMBIG_MV
        if which != SET and not amb:
            continue
        e_px = 2 * np.sqrt((4.0 if nm == 1 else 8.0) ** 2 + e_cal ** 2)
        e = abs(e_px / cal["yb"])
        note = (f"{kind + ' ' if PANEL == 'B' else ''}symbol{'' if nm == 1 else f' split from {nm} merged'}; x fit {cal['nx']} ticks "
                f"rms {cal['xrms']:.1f} px, y fit {cal['ny']} marks rms {cal['yrms']:.1f} px")
        if amb:
            res.append({"x": float(x), "y": None, "px": [float(c), float(r)],
                        "note": f"within {AMBIG_MV} mV of the branch crossing ({xc:.1f} mV, {yc:.2f}): "
                                "branch cannot be told"})
            continue
        res.append({"x": float(x), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                    "px": [float(c), float(r)], "px_lo": float(r + e_px), "px_hi": float(r - e_px), "note": note})
    return res


def _trace(dark, cal, c_start, step, pick):
    """Follow a drawn curve column by column from c_start (pick chooses the run to start on), bridging
    markers and crossings by linear prediction from the last traced stretch."""
    c0, r0, c1, r1 = cal["box"]

    def runs(c):
        return [r0 + 5 + 0.5 * (p + q) for p, q in _runs(dark[r0 + 5:r1 - 30, c]) if q - p < 90]

    c = c_start
    tr = {c: pick(runs(c))}
    end = c1 - 30 if step > 0 else c0 + 30
    while (c < end) if step > 0 else (c > end):
        c += step
        ks = sorted(tr, key=lambda k: abs(k - c))[:40]
        if len(ks) >= 8:
            sl, ic = np.polyfit(ks, [tr[k] for k in ks], 1)
            pred = sl * c + ic
        else:
            pred = tr[ks[0]]
        gap = min(abs(c - k) for k in tr)
        rs = runs(c)
        if not rs:
            continue
        best = min(rs, key=lambda r: abs(r - pred))
        if abs(best - pred) <= 12 + 0.5 * gap:
            tr[c] = best
    return tr


def _crossing(dark, cal, to_val):
    """Where the falling drawn curve (from the top left) meets the upper rising curve (from the right):
    the first column, going right, where the falling curve's row is at or below the rising one's."""
    c0, r0, c1, r1 = cal["box"]
    fall = _trace(dark, cal, c0 + 40, +2, min)
    rise = _trace(dark, cal, c1 - 120, -2, min)
    for c in sorted(set(fall) & set(rise)):
        if c > c0 + 200 and fall[c] >= rise[c]:
            return to_val(c, 0.5 * (fall[c] + rise[c]))
    raise ValueError("the drawn curves were not found to cross")
