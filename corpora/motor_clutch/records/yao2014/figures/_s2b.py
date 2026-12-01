"""Shared reading code for Fig. S2b (p. 11): ln K against force, red (unfolding) and blue
(refolding) open circles with 95% confidence bars and their fitted lines.

Everything is found in the rendered crop:
- the plot box is the frame of near-black lines; ticks point inward from it;
- the y axis is calibrated on the inward ticks of the left frame between the corners,
  matched bottom to top to the printed labels -1, 0, 1, 2, 3 (the -2 and 4 ticks sit on the
  corners and are used as a check only);
- the x axis on the inward ticks of the bottom frame, matched left to right to 4.5, 5, 5.5, 6;
- a point is an open circle with a vertical error bar in the series colour: the bar's stem is
  found as a cluster of columns with a long vertical colour run, the circle by fitting a ring
  along the stem, and each bar end at the centre line of its cap.
"""

import numpy as np

Y_LABELS = [-1.0, 0.0, 1.0, 2.0, 3.0]
X_LABELS = [4.5, 5.0, 5.5, 6.0]


def _runs(v):
    """(start, end) of the runs of True in a 1-d boolean array, end exclusive."""
    v = np.concatenate([[False], np.asarray(v, bool), [False]])
    d = np.diff(v.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def black_mask(img):
    return img.max(axis=2) < 110


def colour_mask(img, colour):
    r, g, b = (img[..., i].astype(int) for i in range(3))
    if colour == "red":
        return (r > 140) & (r - g > 70) & (r - b > 70)
    if colour == "blue":
        return (b > 100) & (b - r > 40) & (b - g > 40)
    raise ValueError(colour)


def frame(black):
    """Rows of the top and bottom frame lines and columns of the left and right ones:
    (top, bottom, left, right) as (first, last) pixel index pairs."""
    H, W = black.shape
    rows = black.sum(axis=1)
    cols = black.sum(axis=0)
    hr = [r for r in range(H) if rows[r] > 0.5 * W * 0.6]
    vc = [c for c in range(W) if cols[c] > 0.5 * H * 0.5]
    hruns = _runs(np.isin(np.arange(H), hr))
    vruns = _runs(np.isin(np.arange(W), vc))
    top, bottom = hruns[0], hruns[-1]
    left, right = vruns[0], vruns[-1]
    return (top[0], top[1] - 1), (bottom[0], bottom[1] - 1), (left[0], left[1] - 1), (right[0], right[1] - 1)


def _ticks(profile_len, lw, min_len):
    """Centres of runs of positions whose inward dark length exceeds min_len."""
    on = profile_len > min_len
    return [(s + e - 1) / 2.0 for s, e in _runs(on)]


def calibrate(img):
    black = black_mask(img)
    (t0, t1), (b0, b1), (l0, l1), (r0, r1) = frame(black)
    lw = max(l1 - l0 + 1, b1 - b0 + 1)
    # y ticks: dark run to the right of the left frame line, rows strictly inside the box
    ylen = np.zeros(black.shape[0])
    for r in range(t1 + 3 * lw, b0 - 3 * lw):
        c = l1 + 1
        while c < r0 and black[r, c]:
            c += 1
        ylen[r] = c - (l1 + 1)
    xlen = np.zeros(black.shape[1])
    for c in range(l1 + 3 * lw, r0 - 3 * lw):
        r = b0 - 1
        while r > t1 and black[r, c]:
            r -= 1
        xlen[c] = (b0 - 1) - r
    ymax, xmax = ylen.max(), xlen.max()
    yt = _ticks(ylen, lw, 0.5 * ymax)
    xt = _ticks(xlen, lw, 0.5 * xmax)
    if len(yt) != len(Y_LABELS) or len(xt) != len(X_LABELS):
        raise RuntimeError(f"found {len(yt)} y ticks and {len(xt)} x ticks")
    yt = sorted(yt, reverse=True)  # bottom to top
    by, ay = np.polyfit(yt, Y_LABELS, 1)
    bx, ax = np.polyfit(xt, X_LABELS, 1)
    ymis = float(np.max(np.abs(np.array(yt) - (np.array(Y_LABELS) - ay) / by)))
    xmis = float(np.max(np.abs(np.array(xt) - (np.array(X_LABELS) - ax) / bx)))
    # check: the corners are -2 and 4
    corner_bot = ay + by * (b0 + b1) / 2
    corner_top = ay + by * (t0 + t1) / 2
    return {"ay": ay, "by": by, "ax": ax, "bx": bx, "ymis": ymis, "xmis": xmis, "lw": lw,
            "box": (l1, t1, r0, b0), "corners": (corner_bot, corner_top)}


def _ring_score(mask, cy, cx, rad, n=72):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ys = np.round(cy + rad * np.sin(a)).astype(int)
    xs = np.round(cx + rad * np.cos(a)).astype(int)
    ok = (ys >= 0) & (ys < mask.shape[0]) & (xs >= 0) & (xs < mask.shape[1])
    return float(mask[ys[ok], xs[ok]].mean()) if ok.any() else 0.0


def read_series(img, colour):
    cal = calibrate(img)
    l1, t1, r0, b0 = cal["box"]
    m = colour_mask(img, colour)
    m[:, : l1 + 2] = False
    m[:, r0 - 1:] = False
    m[: t1 + 2] = False
    m[b0 - 1:] = False
    H, W = m.shape
    # longest vertical colour run in each column
    vrun = np.zeros(W)
    for c in range(W):
        rr = _runs(m[:, c])
        if rr:
            vrun[c] = max(e - s for s, e in rr)
    line_run = np.median(vrun[vrun > 0])
    stems = _runs(vrun > 4 * line_run)
    # a dilated mask tolerates a pixel of offset on the ring
    dil = m.copy()
    dil[1:] |= m[:-1]
    dil[:-1] |= m[1:]
    dil[:, 1:] |= m[:, :-1]
    dil[:, :-1] |= m[:, 1:]
    out = []
    boxh = b0 - t1
    for s, e in stems:
        if e - s < 2:
            continue
        cc = int(np.argmax(vrun[s:e])) + s
        # the stem's columns: those with a run at least 80% of the longest
        sc = [c for c in range(s, e) if vrun[c] >= 0.8 * vrun[cc]]
        col = float(np.mean(sc))
        stem_w = len(sc)
        rr = max(_runs(m[:, cc]), key=lambda se: se[1] - se[0])
        top, bot = rr[0], rr[1] - 1
        # the circle: the largest ring along the stem that lies on the colour almost everywhere
        # (small rings fit inside the stem, its caps or the line and say nothing of the circle)
        best = (-1.0, None, None)
        for rad in np.arange(max(3, 0.004 * boxh), 0.03 * boxh, 0.5):
            sc_, cy_ = max((_ring_score(dil, y, col, rad), y) for y in range(top, bot + 1))
            if sc_ >= 0.9:
                best = (sc_, cy_, rad)
        score, cy, rad = best
        if cy is None:
            out.append({"x": float(cal["ax"] + cal["bx"] * col), "y": None,
                        "note": f"{colour}: no circle found on the stem at column {col:.0f}"})
            continue
        # refine the centre row: mean of the rows whose ring score is within 2% of the best
        cands = [y for y in range(top, bot + 1) if _ring_score(dil, y, col, rad) >= score - 0.02]
        cy = float(np.mean(cands))
        cap = stem_w / 2.0  # the cap is drawn with the stem's line width; its centre line
        bar_top_px = top + cap
        bar_bot_px = bot - cap

        def yv(p):
            return cal["ay"] + cal["by"] * p

        x = cal["ax"] + cal["bx"] * col
        y = yv(cy)
        # 95% reading interval: two pixels of position, the calibration misfit and half the ring scatter
        dpx = 2.0 + cal["ymis"] + (max(cands) - min(cands)) / 2.0
        dval = abs(cal["by"]) * dpx
        dend = abs(cal["by"]) * (stem_w / 2.0 + 1.0 + cal["ymis"])
        out.append({
            "x": float(x), "y": float(y), "lo": float(y - dval), "hi": float(y + dval),
            "px": [col, cy], "px_lo": cy + dpx, "px_hi": cy - dpx,
            "bar_lo": float(yv(bar_bot_px)), "bar_hi": float(yv(bar_top_px)),
            "bar_lo_outer": float(yv(bar_bot_px) - dend), "bar_hi_outer": float(yv(bar_top_px) + dend),
            "note": (f"{colour} circle radius {rad:.1f} px, ring score {score:.2f}; axis misfit "
                     f"x {cal['xmis']:.1f} px, y {cal['ymis']:.1f} px; corners read as "
                     f"{cal['corners'][0]:.3f} and {cal['corners'][1]:.3f} (printed -2 and 4)"),
        })
    return sorted(out, key=lambda d: d["x"])
