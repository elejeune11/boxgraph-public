"""Figs. 8, 9 and 10 (p. 5): shared calibration and curve tracing for the boundary-value simulations
z(x, t) of Eq. 23 at fixed x.

Calibration, all from the image. The scan is slightly skewed and the axes were drawn by hand, so
the map from pixels to (t, z) is affine, not two separate 1-D maps:
- The t axis (z = 0) is a line fitted through the centre of the axis stroke, column by column, where
  the lowest dark run near the bottom is a single stroke (at most 22 px thick, nothing touching it).
  Its slope gives the tilt of the lines of constant z.
- The z axis (t = 0) is a line fitted through the centre of the axis stroke, row by row, in the left
  part of the crop: the dark run (12-30 px wide) that lies furthest right of the tick labels and is
  continued in the rows above and below. Its slope gives the tilt of the lines of constant t.
- z ticks are short marks (10-60 px) running right from the z axis; t ticks are short vertical marks
  standing on the t axis, found after an opening with a vertical line of 15 px, which removes the
  45-degree hatching that also meets the axis; marks wider than 20 px (a tick merged with a hatch
  line or a curve) are not used.
- The tick spacing is the step (within a range set per figure, around the label spacing seen on
  the page) that puts the most marks within 8 px of the axis plus a whole multiple of it; the marks
  are numbered by that multiple and labelled with the printed tick step (0.5 in t and 2 in z for
  Fig. 8; 0.2 and 2 for Fig. 9; 1.0 and 1 for Fig. 10), the axis itself being the printed 0.
  In Fig. 10 the t ticks are about 10 px tall, shorter than the hatching, and cannot be told
  from it; there the centres of the tick labels printed under the axis (1.0, 2.0) stand for the
  ticks (they sit within about 5-10 px of them on the page), and 10 px is added to the t misfit.
  Each mark position is first carried along its tilted grid line to a common reference (the z axis
  for z ticks, the t axis for t ticks); then t and z are least-squares lines through the marks; the
  largest residual (px) is the misfit.

Curves: the curves are drawn about 15-20 px thick and the hatching about 6-8 px, so a morphological
opening with a disk of radius 5 px removes the hatching and keeps the curves. On that mask (without
the axes) a curve is followed column by column (boxgraph.digitize.trace) from a seed point given in
printed axis values on the curve meant (see each reading's file). The value at a requested t is the
centre of the traced run; its 95% interval is the run's half-height plus the z misfit, plus the t
misfit times the local slope, plus 1.5 px for the axis-line fits. Where the run merges with another
curve the whole merged run goes into the interval and the note says so.
"""
import numpy as np
from scipy import ndimage as ndi
from boxgraph import digitize as dg

RAD = 7  # radius (px) of the disk opening that removes the hatching


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def _runs(v):
    idx = np.nonzero(v)[0]
    return [(g[0], g[-1]) for g in _groups(list(idx), 1)] if idx.size else []


def _grid(cands, p0, sign, s_lo, s_hi, tol=8.0):
    best = (0, 0.0, None)
    for s in np.arange(s_lo, s_hi, 0.25):
        k = sign * (np.array(cands) - p0) / s
        dev = np.abs(k - np.round(k)) * s
        ok = (dev <= tol) & (np.round(k) >= 1)
        n = int(ok.sum())
        res = float(dev[ok].sum()) if n else 0.0
        if n > best[0] or (n == best[0] and n and res < best[1]):
            best = (n, res, s)
    s = best[2]
    k = sign * (np.array(cands) - p0) / s
    pairs = {}
    for c, kk in zip(cands, k):
        if abs(kk - round(kk)) * s <= tol and round(kk) >= 1:
            d = abs(kk - round(kk))
            if int(round(kk)) not in pairs or d < pairs[int(round(kk))][1]:
                pairs[int(round(kk))] = (c, d)
    return sorted((k, c) for k, (c, _) in pairs.items())


def _robust_line(u, v, tol=3.0):
    """v = a + b u, refitted without points more than tol px off."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    keep = np.ones(u.size, bool)
    for _ in range(4):
        b, a = np.polyfit(u[keep], v[keep], 1)
        r = np.abs(v - (a + b * u))
        keep = r <= max(tol, 2.5 * np.median(r[keep]))
    b, a = np.polyfit(u[keep], v[keep], 1)
    return a, b, int(keep.sum())


def calibrate(image, x_step, x_range, y_step, y_range, t_labels=False):
    g = image.astype(float).mean(axis=2)
    dk = g < dg.dark_threshold(g)
    H, W = dk.shape
    # rough axes: the lowest band of mostly dark rows; the first band of columns at least 30% dark
    rows = [r for r in range(H) if dk[r].mean() > 0.5]
    rb = _groups(rows, 1)[-1]
    cols = [c for c in range(W) if dk[:, c].mean() > 0.3]
    cb = _groups(cols, 1)[0]
    # t axis line: per column, the dark run that covers the rough axis band, if it is a single thin stroke
    pu, pv = [], []
    for c in range(cb[-1] + 40, W - 40, 4):
        for s, e in _runs(dk[:, c]):
            if s <= rb[-1] and e >= rb[0]:
                if e - s + 1 <= 22 and not dk[s - 3, c] and not dk[min(e + 3, H - 1), c]:
                    pu.append(c)
                    pv.append((s + e) / 2 + 0.5)
    xa, xb, nx = _robust_line(pu, pv)  # row of the t axis = xa + xb * col
    # z axis line: per row, the dark run 12-30 px wide nearest the rough axis band
    qu, qv = [], []
    for r in range(40, int(xa + xb * cb[0]) - 60, 4):
        best = None
        for s, e in _runs(dk[r, : cb[-1] + 60]):
            w = e - s + 1
            mid = (s + e) / 2 + 0.5
            if 10 <= w <= 30 and abs(mid - (cb[0] + cb[-1]) / 2) <= 45:
                if best is None or mid > best:
                    best = mid
        if best is not None:
            qu.append(r)
            qv.append(best)
    ya, yb, ny = _robust_line(qu, qv)  # column of the z axis = ya + yb * row
    # origin: where the two lines meet
    r0 = (xa + xb * ya) / (1 - xb * yb)
    c0 = ya + yb * r0
    # z ticks: short runs right of the z axis, measured from the axis line in each row
    cnt, at_col = [], []
    for r in range(H):
        # dark length from the axis centre to the right: the half stroke, or the half stroke and a tick
        e = int(round(ya + yb * r))
        m = 0
        while e + m < W and dk[r, e + m]:
            m += 1
        cnt.append(m)
        at_col.append(e)
    width = np.median([cnt[r] for r in range(H) if 0 < cnt[r] < 40]) if any(0 < x < 40 for x in cnt) else 10
    yt = []
    for gr in _groups([r for r in range(int(r0) - 30) if width + 10 <= cnt[r] <= width + 60]):
        if len(gr) <= 20:
            rr = np.mean(gr) + 0.5
            yt.append(rr - xb * (c0 - at_col[int(rr)]))  # carried along the tilted z-level line to the axis column
    yk = _grid(yt, r0, -1, *y_range)
    zp = np.array([r0] + [r for _, r in yk])
    zl = np.array([0.0] + [k * y_step for k, _ in yk])
    bz, az = np.polyfit(zp, zl, 1)
    misz = float(np.max(np.abs(zp - (zl - az) / bz)))
    # t ticks: vertical marks standing on the t axis
    top = int(np.floor(min(xa + xb * cb[-1], xa + xb * (W - 1)))) - 1
    band = dk[top - 60: top + 1, :].copy()
    op = ndi.binary_opening(band, structure=np.ones((15, 1), bool))
    xt = []
    if t_labels:
        # tick labels below the axis: dark components in a band under the axis, grouped into labels
        # ("1.0" = three blobs) by horizontal gaps under 40 px; a label's centre stands for its tick
        bot = int(np.ceil(max(xa + xb * cb[-1], xa + xb * (W - 1)))) + 25
        lab, n = ndi.label(dk[bot: bot + 160, :])
        boxes = sorted((sl[1].start, sl[1].stop) for sl in ndi.find_objects(lab)
                       if sl[0].stop - sl[0].start >= 25 and sl[1].start > c0 + 100)
        merged = []
        for a, b in boxes:
            if merged and a - merged[-1][1] < 40:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        for a, b in merged:
            cc = (a + b) / 2
            xt.append(cc - yb * (xa + xb * cc - r0))
    else:
        touch = op[-6:, :].any(axis=0)
        for gr in _groups(list(np.nonzero(touch)[0]), 1):
            if gr[0] <= cb[-1] + 20 or len(gr) > 20 or len(gr) < 3:
                continue
            cc = np.mean(gr) + 0.5
            rr = xa + xb * cc
            xt.append(cc - yb * (rr - r0))  # carried along the tilted t-level line to the t axis row of the origin
    xk = _grid(xt, c0, 1, *x_range, tol=(25.0 if t_labels else 8.0))
    tp = np.array([c0] + [c for _, c in xk])
    tl = np.array([0.0] + [k * x_step for k, _ in xk])
    bt, at = np.polyfit(tp, tl, 1)
    mist = float(np.max(np.abs(tp - (tl - at) / bt))) + (10.0 if t_labels else 0.0)
    yy, xx = np.mgrid[-RAD:RAD + 1, -RAD:RAD + 1]
    m = ndi.binary_opening(dk, structure=(xx * xx + yy * yy) <= RAD * RAD)
    for c in range(W):
        rr = int(round(xa + xb * c))
        m[rr - 12:, c] = False
    for r in range(H):
        cc = int(round(ya + yb * r))
        m[r, : cc + 14] = False
    return dict(mask=m, xa=xa, xb=xb, ya=ya, yb=yb, r0=r0, c0=c0, az=az, bz=bz, at=at, bt=bt,
                misz=misz, mist=mist, zp=zp, zl=zl, tp=tp, tl=tl, nx=nx, ny=ny)


def to_value(cal, col, row):
    """(t, z) of a pixel: carry it along the tilted grid lines to the reference row / column."""
    t = cal["at"] + cal["bt"] * (col - cal["yb"] * (row - cal["r0"]))
    z = cal["az"] + cal["bz"] * (row - cal["xb"] * (col - cal["c0"]))
    return t, z


def to_pixel(cal, t, z):
    a = np.array([[cal["bt"], -cal["bt"] * cal["yb"]], [-cal["bz"] * cal["xb"], cal["bz"]]])
    # t - at = bt*col - bt*yb*row + bt*yb*r0 ; z - az = bz*row - bz*xb*col + bz*xb*c0
    b = np.array([t - cal["at"] - cal["bt"] * cal["yb"] * cal["r0"], z - cal["az"] - cal["bz"] * cal["xb"] * cal["c0"]])
    col, row = np.linalg.solve(a, b)
    return float(col), float(row)


def note(cal, what):
    return (f"{what}; t marks {np.round(cal['tp'], 1).tolist()} px = {np.round(cal['tl'], 3).tolist()}, misfit "
            f"{cal['mist']:.1f} px; z marks {np.round(cal['zp'], 1).tolist()} px = {cal['zl'].tolist()}, misfit "
            f"{cal['misz']:.1f} px; t axis tilt {cal['xb']:.4f} ({cal['nx']} pts), z axis tilt {cal['yb']:.4f} "
            f"({cal['ny']} pts)")


def read_segments(image, at, segments, x_step, x_range, y_step, y_range, what="", max_gap=12, t_labels=False):
    """segments: [(t_lo, t_hi, seed)]; each requested t is read on the trace from the seed of the
    segment that holds it (a curve that runs into another one is seeded again past the meeting)."""
    cal = calibrate(image, x_step, x_range, y_step, y_range, t_labels)
    out = []
    for a in at:
        seg = next((s for s in segments if s[0] <= float(a) <= s[1]), None)
        if seg is None:
            out.append({"x": float(a), "y": None, "note": "no segment of this curve is seeded here"})
            continue
        out += read_curve(image, [a], seg[2], x_step, x_range, y_step, y_range, what, max_gap, t_labels, cal)
    return out


def read_curve(image, at, seed, x_step, x_range, y_step, y_range, what="", max_gap=12, t_labels=False, cal=None):
    cal = cal or calibrate(image, x_step, x_range, y_step, y_range, t_labels)
    sc, sr = to_pixel(cal, seed[0], seed[1])
    path = dg.trace(cal["mask"], (sc, sr), max_gap=max_gap)
    note0 = note(cal, what)
    out = []
    for a in at:
        # the column where the curve is at time a: t depends a little on the row (tilted grid)
        c = to_pixel(cal, float(a), seed[1])[0]
        for _ in range(3):
            ci = int(round(c))
            if ci not in path:
                break
            c = to_pixel(cal, float(a), to_value(cal, ci, path[ci][0])[1])[0]
        ci = int(round(c))
        if ci not in path:
            out.append({"x": float(a), "y": None, "note": "curve not traced at this column; " + note0})
            continue
        centre, half, amb = path[ci]
        nb = [path[k][0] for k in (ci - 12, ci + 12) if k in path]
        slope = abs(nb[1] - nb[0]) / 24 if len(nb) == 2 else 0.0
        e_px = half + cal["misz"] + slope * cal["mist"] + 1.5
        y = to_value(cal, ci, centre)[1]
        lo = to_value(cal, ci, centre + e_px)[1]
        hi = to_value(cal, ci, centre - e_px)[1]
        out.append({"x": float(a), "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
                    "px": [float(ci), float(centre)], "px_lo": float(centre - e_px), "px_hi": float(centre + e_px),
                    "note": ("merged with another curve; " if amb else "") + f"run half-height {half:.1f} px; " + note0})
    return out
