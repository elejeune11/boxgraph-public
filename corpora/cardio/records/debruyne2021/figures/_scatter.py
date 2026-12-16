"""Shared reading code for the scatter plots of debruyne2021: Fig. 2A, 2B (PDF p. 5) and Fig. 3A, 3B
(PDF p. 6), one open circle (blue outline, light fill) per artery, 30 arteries per panel.

The panels are vector graphics, rendered at 1200 dpi. Everything below comes from the image; the
only numbers typed in are the printed tick labels, passed in by each reading.

Calibration
  axes      black ink is gray < 100. The x axis is the lowest group of rows with black over half the
            width; the y axis the leftmost group of columns with black over 40% of the height.
  ticks     for each column, the length of the black run hanging just below the x axis; columns whose
            run is at least 0.6 of the longest are ticks, grouped, matched left to right to the printed
            labels. The same for the runs standing left of the y axis, matched bottom to top.
            Straight-line fit; the largest misfit (pixels) is reported and added to every interval.
Markers
  the outline colour (the blue of the markers' rings, which the regression and reference lines
  share) is found as the commonest saturated blue in the plot. The marker fill is translucent, so a
  ring under another marker shows through it in a lighter blue; the ring mask takes both (red channel
  below 80% of the way from the outline to the fill). The ring width and radius are measured on the
  crisp outline colour alone (runs under 40 px across rows and columns; the annulus radius whose
  template matches best). Markers are taken greedily: the best-matching centre whose disk interior
  is mostly marker fill (darker than the plot background and the confidence band, not black) is
  accepted, its ring band is removed from the mask, and the search repeats until the best match
  covers less than 40% of a ring. Straight lines match a ring poorly and are not taken.
  A second pass looks for a marker drawn almost on top of an accepted one: with every accepted
  ring removed, a ring of the same size at least 28% present around a centre 3 px to a third of the
  radius away. A marker hidden wholly under another (offset of a few pixels, its ring covered by
  the top ring) cannot be found, so the count can be below 30.
Intervals (95%)
  a marker whose ring is at least 70% visible: centre +- (2 px + the calibration misfit); a marker
  partly hidden or found in the second pass: +- (a quarter of the radius + the misfit).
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


def calibrate(image, xlabels, ylabels):
    img = image[..., :3].astype(float)
    g = img.mean(axis=2)
    d = g < 100
    H, W = d.shape
    xr = _groups(np.flatnonzero(d.sum(1) > 0.5 * W))[-1]
    yc = _groups(np.flatnonzero(d.sum(0) > 0.4 * H))[0]
    below = np.array([_run(d[xr[-1] + 1:, c]) for c in range(W)])
    below[: yc[-1] + 2] = 0
    big = below >= 0.6 * below.max()
    xt = [float(np.mean(gg)) + 0.5 for gg in _groups(np.flatnonzero(big))]
    xa, xb, xm = _fit(xt, xlabels, "x axis")
    left = np.array([_run(d[r, : yc[0]][::-1]) for r in range(H)])
    left[xr[0] - 2:] = 0
    big = left >= 0.6 * left.max()
    yt = sorted([float(np.mean(gg)) + 0.5 for gg in _groups(np.flatnonzero(big))], reverse=True)
    ya, yb, ym = _fit(yt, ylabels, "y axis")
    return {"img": img, "d": d, "x": (xa, xb, xm), "y": (ya, yb, ym), "xr": xr, "yc": yc}


def _annulus(r, w):
    rr = int(np.ceil(r + w))
    yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
    dist = np.hypot(xx, yy)
    return (np.abs(dist - r) <= w / 2.0).astype(float)


def _disk(r):
    rr = int(np.ceil(r))
    yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
    return (np.hypot(xx, yy) <= r).astype(float)


def markers(cal):
    img = cal["img"]
    H, W = cal["d"].shape
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    # the plot interior, inside the axes
    inside = np.zeros((H, W), bool)
    inside[: cal["xr"][0] - 2, cal["yc"][-1] + 3:] = True
    sat = (B - R > 70) & (B > 150) & inside
    q = (img[sat] // 8).astype(int)
    vals, cnt = np.unique(q, axis=0, return_counts=True)
    oc = vals[np.argmax(cnt)] * 8 + 4.0
    # the marker fill is translucent: a ring drawn under another marker shows through it in a lighter
    # blue (about halfway between the outline and the fill), so the ring mask takes every blue pixel
    # whose red channel is below the midpoint of that lighter blue and a doubled fill; the plot
    # background, the band and single or doubled fill are all lighter than this.
    fill = (R < 210) & (R > 150) & inside
    fr = float(np.median(R[fill & ~((np.abs(img - oc).max(axis=2) < 40))])) if fill.any() else 200.0
    cut = oc[0] + 0.8 * (fr - oc[0])
    crisp = (np.abs(img - oc).max(axis=2) < 40) & inside
    outline = (R < cut) & (B - R > 40) & inside
    body = fill | outline
    # ring width and radius from the crisp outline colour alone (rings in full view)
    # (runs across rows and columns; runs of 40 px or more are line segments, not ring crossings)
    widths = []
    for r in range(0, H, 7):
        for gg in _groups(np.flatnonzero(crisp[r])):
            if len(gg) < 40:
                widths.append(len(gg))
    for c in range(0, W, 7):
        for gg in _groups(np.flatnonzero(crisp[:, c])):
            if len(gg) < 40:
                widths.append(len(gg))
    w = float(np.bincount(widths).argmax()) if widths else 8.0
    w = max(w, 4.0)
    mc = crisp.astype(float)
    best = None
    for rad in np.arange(25, 70, 1.0):
        k = _annulus(rad - w / 2.0, w)
        resp = fftconvolve(mc, k, mode="same") / k.sum()
        s = float(resp.max())
        if best is None or s > best[0]:
            best = (s, rad)
    rad = best[1]
    rc = rad - w / 2.0  # ring centre-line radius
    k = _annulus(rc, w)
    ksum = k.sum()
    kin = _disk(0.6 * rc)
    inner = fftconvolve(body.astype(float), kin, mode="same") / kin.sum()
    found = []
    mask = outline.astype(float)
    resp = fftconvolve(mask, k, mode="same") / ksum
    half = k.shape[0] // 2
    for _ in range(60):
        score = resp * (inner >= 0.85)
        i = int(np.argmax(score))
        s = float(score.flat[i])
        if s < 0.40:
            break
        row, col = divmod(i, W)
        # sub-pixel centre: centroid of the response peak above 90% of its maximum
        r0, r1, c0, c1 = max(row - 4, 0), row + 5, max(col - 4, 0), col + 5
        win = resp[r0:r1, c0:c1]
        sel = win >= 0.9 * s
        rr, cc = np.nonzero(sel)
        prow, pcol = float(rr.mean() + r0), float(cc.mean() + c0)
        found.append((prow + 0.5, pcol + 0.5, s))
        # remove this ring from the mask (rings of other markers seen through its fill are kept),
        # recompute the response nearby
        yy, xx = np.ogrid[:H, :W]
        rm = np.abs(np.hypot(yy - prow, xx - pcol) - rc) <= w / 2.0 + 3
        mask[rm] = 0
        a0, a1 = max(row - 3 * half, 0), min(row + 3 * half + 1, H)
        b0, b1 = max(col - 3 * half, 0), min(col + 3 * half + 1, W)
        e0, e1 = max(a0 - half, 0), min(a1 + half, H)
        f0, f1 = max(b0 - half, 0), min(b1 + half, W)
        sub = fftconvolve(mask[e0:e1, f0:f1], k, mode="same") / ksum
        resp[a0:a1, b0:b1] = sub[a0 - e0: a1 - e0, b0 - f0: b1 - f0]
    # second pass: a marker drawn almost on top of another (offset under a third of the radius).
    # Every accepted ring is removed exactly (its band, 1 px margin); where at least 28% of a ring
    # of the same size remains around a centre a few pixels from an accepted marker (not at the edge
    # of that search window, where a neighbouring marker would be), a second marker is placed there.
    yy, xx = np.ogrid[:H, :W]
    rest = outline.astype(float)
    for prow, pcol, s in found:
        rest[np.abs(np.hypot(yy - prow + 0.5, xx - pcol + 0.5) - rc) <= w / 2.0 + 1] = 0
    resp2 = fftconvolve(rest, k, mode="same") / ksum
    q = int(rc / 3)
    extra = []
    for prow, pcol, s in found:
        r0, c0 = int(prow), int(pcol)
        win = resp2[r0 - q: r0 + q + 1, c0 - q: c0 + q + 1]
        i, j = np.unravel_index(int(np.argmax(win)), win.shape)
        if win[i, j] >= 0.28 and 0 < i < 2 * q and 0 < j < 2 * q and (i - q) ** 2 + (j - q) ** 2 >= 9:
            extra.append((r0 - q + i + 0.5, c0 - q + j + 0.5, -float(win[i, j])))
    found += extra
    return found, rad, w


def read_points(image, xlabels, ylabels):
    cal = calibrate(image, xlabels, ylabels)
    pts, rad, w = markers(cal)
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    res = []
    for row, col, s in pts:
        if s < 0:  # from the second pass: a marker almost wholly under another
            half = rad / 4.0
            note = "second marker almost under another ({:.0f}% of its ring left once the top ring is removed)".format(-100 * s)
        else:
            half = 2.0 if s >= 0.7 else rad / 4.0
            note = "ring {:.0f}% visible".format(100 * s) + ("" if s >= 0.7 else ", partly hidden")
        hy, hx = half + ym, half + xm
        x = xa + xb * col
        y = ya + yb * row
        ylo, yhi = sorted([ya + yb * (row + hy), ya + yb * (row - hy)])
        res.append({"x": float(x), "y": float(y), "lo": float(ylo), "hi": float(yhi),
                    "px": [float(col), float(row)], "px_lo": float(row - hy), "px_hi": float(row + hy),
                    "note": f"{note}; x +-{abs(xb) * hx:.3g}; marker radius {rad:.0f} px, ring {w:.0f} px; "
                            f"misfit x {xm:.1f} px, y {ym:.1f} px"})
    res.sort(key=lambda p: (p["x"], p["y"]))
    return res
