"""Shared reading code for Supplementary Figs. S2 (PDF p. 25: Pa and heart rate) and S3 (PDF p. 26: APV
and Pd/Pa) of debruyne2021. Each panel has three categories (Baseline, Rest, Hyperemia), the individual
values of the 30 arteries, and the group mean with an error bar.

The panels are raster images embedded in the Supplement. Everything below comes from the image; the
only numbers typed in are the printed y tick labels, passed in by each reading, and the category
numbers 1, 2, 3 given to the x ticks (Baseline, Rest, Hyperemia, left to right, as labelled).

Calibration
  frame     ink is gray < 128. The x axis is the lowest group of rows with ink over half the width
            (the bottom of the plot frame); the y axis the leftmost group of columns with ink over 40%
            of the height (its left side).
  y ticks   for each row, the length of the ink run standing left of the y axis; rows whose run is at
            least 0.6 of the longest are ticks, grouped, matched bottom to top to the labels.
            Straight-line fit; the largest misfit (pixels) is reported and added to every interval.
  x ticks   the same with the runs hanging below the x axis: three ticks, the categories 1, 2, 3.
Mean and error bar
  S2 (dark red, R > 80, G and B < 50): the three largest dark-red components, left to right, are the
            categories 1, 2, 3 (each drawn just right of its tick). In each, the stem width is the
            commonest row width; the caps are the rows at the top and bottom more than three stem
            widths wide, and each error-bar end is the middle of its cap; the mean is the middle of
            the run of rows between the caps more than twice the stem width (the round marker).
  S3 (black, gray < 50, drawn at the tick): the black ink near each tick column opened with a disk
            removes the thin stem and the line joining the means, leaving the round marker; its
            centroid is the mean. The stem is then followed up and down from the marker along its
            column (gaps up to three pixels bridged); its ends are the error-bar ends (no caps).
  Intervals: mean +- (2 px + misfit); bar ends +- (half the cap thickness or 2 px, + misfit).
Individual values
  S2: black dots (gray < 60) within one dot diameter of each tick column; S3: the translucent
  coloured fill (red or blue) of the jittered circles, each assigned to the nearest tick. The mask is
  opened with a small disk (removing text, bracket and stem strokes), the dot diameter d is taken from
  the blobs that are single dots (square bounding box, filled fraction near pi/4), and in each blob
  dots are placed greedily: a disk of diameter d where it covers the most mask not yet covered (its
  centre where the disk is at least 85% inside the mask), until the next would add under a third of
  a dot's area. Dots wholly hidden behind others (identical values) cannot be found, so a category
  can have fewer than 30. Intervals: a lone dot +- (2 px + misfit); a dot in a fused blob +- (d/4 +
  misfit).
"""

import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _run(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def _fit(pos, labels, what):
    if len(pos) != len(labels):
        raise ValueError(f"{what}: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    p = np.array(pos, float)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis


def _disk(r):
    r = max(int(round(r)), 1)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (xx * xx + yy * yy) <= r * r


def calibrate(image, ylabels):
    img = image[..., :3].astype(float)
    g = img.mean(axis=2)
    d = g < 128
    H, W = d.shape
    xr = _groups(np.flatnonzero(d.sum(1) > 0.5 * W))[-1]
    yc = _groups(np.flatnonzero(d.sum(0) > 0.4 * H))[0]
    tr = _groups(np.flatnonzero(d.sum(1) > 0.5 * W))[0]
    rc = _groups(np.flatnonzero(d.sum(0) > 0.4 * H))[-1]
    left = np.array([_run(d[r, : yc[0]][::-1]) for r in range(H)])
    left[xr[0] - 2:] = 0
    left[: tr[-1] + 2] = 0
    big = left >= 0.6 * left.max()
    yt = sorted([float(np.mean(gg)) + 0.5 for gg in _groups(np.flatnonzero(big))], reverse=True)
    ya, yb, ym = _fit(yt, ylabels, "y axis")
    below = np.array([_run(d[xr[-1] + 1:, c]) for c in range(W)])
    below[: yc[-1] + 2] = 0
    below[rc[0] - 1:] = 0
    big = below >= 0.6 * below.max()
    xt = [float(np.mean(gg)) + 0.5 for gg in _groups(np.flatnonzero(big))]
    if len(xt) != 3:
        raise ValueError(f"x axis: {len(xt)} category ticks found: {xt}")
    return {"img": img, "g": g, "y": (ya, yb, ym), "xt": xt, "xr": xr, "yc": yc, "tr": tr, "rc": rc}


def _rec(cal, k, row, col, half, note, **extra):
    ya, yb, ym = cal["y"]
    h = half + ym
    lo, hi = sorted([ya + yb * (row + h), ya + yb * (row - h)])
    out = {"x": float(k), "y": float(ya + yb * row), "lo": float(lo), "hi": float(hi),
           "px": [float(col), float(row)], "px_lo": float(row - h), "px_hi": float(row + h), "note": note}
    out.update(extra)
    return out


def _bar(cal, top, bot, ht, hb):
    ya, yb, ym = cal["y"]
    hi = ya + yb * top
    lo = ya + yb * bot
    return {"bar_hi": float(hi), "bar_lo": float(lo),
            "bar_hi_outer": float(hi + abs(yb) * (ht + ym)), "bar_lo_outer": float(lo - abs(yb) * (hb + ym)),
            "px_bar": [float(top), float(bot)]}


def means_red(image, ylabels):
    """S2: the dark-red mean markers with capped error bars."""
    cal = calibrate(image, ylabels)
    img = cal["img"]
    red = (img[..., 0] > 80) & (img[..., 1] < 50) & (img[..., 2] < 50)
    lab, n = ndimage.label(red)
    sizes = ndimage.sum(red, lab, range(1, n + 1))
    keep = sorted(np.argsort(-sizes)[:3] + 1, key=lambda k: ndimage.center_of_mass(red, lab, k)[1])
    ym = cal["y"][2]
    out = []
    for k, lbl in enumerate(keep, start=1):
        comp = lab == lbl
        rows = np.flatnonzero(comp.any(axis=1))
        w = comp.sum(axis=1)
        sw = float(np.bincount(w[rows]).argmax())
        cols = np.flatnonzero(comp.any(axis=0))
        stem = int(np.argmax(comp.sum(axis=0)))
        top, bot = rows[0], rows[-1]
        wide = np.flatnonzero(w > 3 * sw)
        tcap = [r for r in _groups(wide) if r[0] == top or r[0] <= top + 1]
        bcap = [r for r in _groups(wide) if r[-1] >= bot - 1]
        tc = tcap[0] if tcap else [top]
        bc = bcap[-1] if bcap else [bot]
        trow = (tc[0] + tc[-1]) / 2.0 + 0.5
        brow = (bc[0] + bc[-1]) / 2.0 + 0.5
        mid = [r for r in range(tc[-1] + 1, bc[0]) if w[r] > 2 * sw]
        runs = _groups(mid)
        dot = max(runs, key=len)
        row = (dot[0] + dot[-1]) / 2.0 + 0.5
        rec = _rec(cal, k, row, float(stem) + 0.5, 2.0,
                   f"marker {len(dot)} px tall; stem {sw:.0f} px; caps {len(tc)} and {len(bc)} px thick; "
                   f"component columns {cols[0]}-{cols[-1]}; misfit {ym:.1f} px")
        rec.update(_bar(cal, trow, brow, len(tc) / 2.0, len(bc) / 2.0))  # px_bar: rows of the bar ends
        out.append(rec)
    return out


def means_black(image, ylabels):
    """S3: the black mean markers with uncapped error bars, at the category ticks."""
    cal = calibrate(image, ylabels)
    g = cal["g"]
    blk = g < 50
    H, W = blk.shape
    inside = np.zeros_like(blk)
    inside[cal["tr"][-1] + 3: cal["xr"][0] - 2, cal["yc"][-1] + 3: cal["rc"][0] - 2] = True
    blk &= inside
    sp = cal["xt"][1] - cal["xt"][0]
    ym = cal["y"][2]
    out = []
    for k, xc in enumerate(cal["xt"], start=1):
        c0, c1 = int(xc - 0.15 * sp), int(xc + 0.15 * sp)
        sub = np.zeros_like(blk)
        sub[:, c0:c1] = blk[:, c0:c1]
        # the stem width: the commonest run width of black along rows near the tick column
        ws = [len(gg) for r in range(0, H, 3) for gg in _groups(np.flatnonzero(sub[r])) if len(gg) < 30]
        sw = float(np.bincount(ws).argmax()) if ws else 4.0
        op = ndimage.binary_opening(sub, structure=_disk(2.5 * sw))
        lab, n = ndimage.label(op)
        if n == 0:
            out.append({"x": float(k), "y": None, "note": "no round black marker found near the tick"})
            continue
        cents = [ndimage.center_of_mass(op, lab, i) for i in range(1, n + 1)]
        sizes = ndimage.sum(op, lab, range(1, n + 1))
        i = int(np.argmax(sizes))
        row, col = cents[i][0] + 0.5, cents[i][1] + 0.5
        comp = lab == (i + 1)
        rr = np.flatnonzero(comp.any(axis=1))
        band = blk[:, max(int(col) - int(sw), 0): int(col) + int(sw) + 1].any(axis=1)

        def walk(start, step):
            r, gap, last = start, 0, start
            while 0 <= r < H:
                if band[r]:
                    last, gap = r, 0
                else:
                    gap += 1
                    if gap > 3:
                        break
                r += step
            return last

        top = walk(rr[0], -1)
        bot = walk(rr[-1], 1)
        rec = _rec(cal, k, row, col, 2.0,
                   f"marker {len(rr)} px across; stem {sw:.0f} px wide, ends at rows {top} and {bot} "
                   f"(no caps); misfit {ym:.1f} px")
        rec.update(_bar(cal, top + 0.5, bot + 0.5, 2.0, 2.0))  # px_bar: rows of the bar ends
        out.append(rec)
    return out


def _place(mask, dm):
    """Greedy disk placement in each blob of `mask`; returns (row, col, n in blob)."""
    r = int(round(dm / 2.0))
    disk = _disk(r).astype(float)
    area = disk.sum()
    lab, n = ndimage.label(mask)
    out = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        r0, c0 = max(s[0].start - r - 2, 0), max(s[1].start - r - 2, 0)
        sub = lab[r0: s[0].stop + r + 2, c0: s[1].stop + r + 2] == k
        if sub.sum() < 0.4 * area:
            continue
        inside = fftconvolve(sub.astype(float), disk, mode="same") >= 0.85 * area
        unc = sub.copy()
        cens = []
        yy, xx = np.ogrid[: sub.shape[0], : sub.shape[1]]
        while True:
            gain = fftconvolve(unc.astype(float), disk, mode="same")
            gain[~inside] = 0
            i = int(np.argmax(gain))
            if gain.flat[i] < area / 3.0:
                break
            rr, cc = divmod(i, sub.shape[1])
            cens.append((rr, cc))
            unc &= (yy - rr) ** 2 + (xx - cc) ** 2 > r * r
        if not cens:
            rows, cols = np.nonzero(sub)
            cens = [(rows.mean(), cols.mean())]
        for rr, cc in cens:
            out.append((rr + r0 + 0.5, cc + c0 + 0.5, len(cens)))
    return out


def _diameter(mask):
    lab, n = ndimage.label(mask)
    diam = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        fill = (lab[s] == k).sum() / float(h * w)
        if 0.85 < h / w < 1.18 and 0.68 < fill < 0.87 and h > 10:
            diam.append((h + w) / 2.0)
    if not diam:
        raise ValueError("no single dot found to size the dots")
    return float(np.median(diam))


def individual(image, ylabels, category, kind):
    """Individual values of one category (1, 2, 3). kind: 'black' (S2) or 'red' / 'blue' (S3)."""
    cal = calibrate(image, ylabels)
    img = cal["img"]
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    H, W = R.shape
    inside = np.zeros((H, W), bool)
    inside[cal["tr"][-1] + 3: cal["xr"][0] - 2, cal["yc"][-1] + 3: cal["rc"][0] - 2] = True
    if kind == "black":
        m = (cal["g"] < 60) & inside
    elif kind == "red":
        m = (R - G > 60) & (R > 150) & inside
    else:
        m = (B - R > 60) & (B > 150) & inside
    m = ndimage.binary_opening(m, structure=_disk(5))
    dm = _diameter(m)
    m = ndimage.binary_opening(m, structure=_disk(dm / 5.0))
    xt = cal["xt"]
    sp = xt[1] - xt[0]
    pts = _place(m, dm)
    ym = cal["y"][2]
    out = []
    for row, col, cnt in pts:
        k = int(np.argmin([abs(col - x) for x in xt])) + 1
        if k != category or abs(col - xt[k - 1]) > 0.45 * sp:
            continue
        if kind == "black" and abs(col - xt[k - 1]) > dm:
            continue
        half = 2.0 if cnt == 1 else dm / 4.0
        note = ("lone dot" if cnt == 1 else f"one of {cnt} dots placed in a fused blob") + \
            f"; dot {dm:.0f} px; column {col - xt[k - 1]:+.0f} px from the tick; misfit {ym:.1f} px"
        out.append(_rec(cal, k, row, col, half, note))
    out.sort(key=lambda p: (p["y"], p["px"][0]))
    return out
