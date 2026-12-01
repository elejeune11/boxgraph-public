"""Fig. 4a inset (p. 5): histogram of the Vd1 dissociation step sizes at 40 pN, read bar by bar.

Everything is found in the crop (the inset alone, at 1800 dpi):
- the inset frame: the longest dark vertical line (left axis) and the longest dark horizontal
  line below the middle (bottom axis);
- the x axis from the outward ticks below the bottom axis: the long ones (majors, longer than
  0.7 of the 90th percentile of tick lengths) matched left to right to the printed 0.5, 1.0, ..., 5.0;
  the 0.5 tick continues the left axis and is placed at its centre;
- the y axis from the outward ticks left of the left axis: the long ones matched bottom to top
  to the printed 0, 5, ..., 40;
- the bars: red outlines over pink hatching. The bin edges are the columns with a long unbroken
  reddish run (vertical outlines; hatching gives short runs only); each bar's top is the red outline row, taken per column over the middle half of the
  bar as the topmost saturated-red pixel run, and the most common row wins (the drawn black
  Gaussian covers the outline over a few columns of some bars, where the topmost red is lower).
A position with no bar under it reads 0.
"""

import numpy as np

X_LABELS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
Y_LABELS = [0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0]


def _runs(v):
    v = np.concatenate([[False], np.asarray(v, bool), [False]])
    d = np.diff(v.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def read(image, at):
    img = image.astype(int)
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    dark = img.max(axis=2) < 120
    red = (R > 170) & (G < 110) & (B < 110)
    H, W = dark.shape
    # left axis: the column with the longest vertical dark run
    best = (0, 0, 0, 0)
    for c in range(W // 3):
        for s, e in _runs(dark[:, c]):
            if e - s > best[0]:
                best = (e - s, c, s, e)
    vcols = [c for c in range(W // 3) if any(e - s > 0.9 * best[0] for s, e in _runs(dark[:, c]))]
    left0, left1 = min(vcols), max(vcols)
    lw = left1 - left0 + 1
    top_px, bot_px = best[2], best[3]
    # bottom axis: the rows near the bottom of the left axis with the longest horizontal run
    hrows = []
    for r in range(bot_px - 3 * lw - 40, min(H, bot_px + 40)):
        if max((e - s for s, e in _runs(dark[r])), default=0) > 0.6 * W:
            hrows.append(r)
    hr = _runs(np.isin(np.arange(H), hrows))
    b0, b1 = hr[-1][0], hr[-1][1] - 1
    right_cols = [c for c in range(W // 2, W) if dark[top_px + 50:b0, c].mean() > 0.9]
    right0 = min(right_cols)
    # x ticks below the bottom axis
    xlen = np.zeros(W)
    for c in range(left0, max(right_cols) + 1):
        r = b1 + 1
        while r < H and dark[r, c]:
            r += 1
        xlen[c] = r - (b1 + 1)
    # majors are the long ticks; the 0.5 tick is the left axis itself, run on below the bottom axis
    xr = [(s, e) for s, e in _runs(xlen > 0) if e > left0 - lw and s < max(right_cols) + lw]
    xmax = np.array([xlen[s:e].max() for s, e in xr])
    xthr = 0.7 * np.percentile(xmax, 90)
    xt = []
    for (s, e), m in zip(xr, xmax):
        if m <= xthr:
            continue
        if s <= left1 and e > left0:
            xt.append((left0 + left1) / 2.0)
        else:
            cs = [c for c in range(s, e) if xlen[c] > xthr]
            xt.append((min(cs) + max(cs)) / 2.0)
    if len(xt) != len(X_LABELS):
        raise RuntimeError(f"found {len(xt)} major x ticks, expected {len(X_LABELS)}")
    bx, ax = np.polyfit(xt, X_LABELS, 1)
    xmis = float(np.max(np.abs(np.array(xt) - (np.array(X_LABELS) - ax) / bx)))
    # y ticks left of the left axis
    ylen = np.zeros(H)
    for r in range(top_px, b1 + 1):
        c = left0 - 1
        while c >= 0 and dark[r, c]:
            c -= 1
        ylen[r] = left0 - 1 - c
    yr = [(s, e) for s, e in _runs(ylen > 0) if s < b1 + lw]
    ymax = np.array([ylen[s:e].max() for s, e in yr])
    ythr = 0.7 * np.percentile(ymax, 90)
    yt = []
    for (s, e), m in zip(yr, ymax):
        if m <= ythr:
            continue
        if s <= b1 and e > b0:
            yt.append((b0 + b1) / 2.0)
        else:
            rs = [r for r in range(s, e) if ylen[r] > ythr]
            yt.append((min(rs) + max(rs)) / 2.0)
    yt = sorted(yt, reverse=True)
    if len(yt) != len(Y_LABELS):
        raise RuntimeError(f"found {len(yt)} major y ticks, expected {len(Y_LABELS)}")
    by, ay = np.polyfit(yt, Y_LABELS, 1)
    ymis = float(np.max(np.abs(np.array(yt) - (np.array(Y_LABELS) - ay) / by)))
    # bin edges: columns holding a long unbroken reddish run (the vertical outlines; the diagonal hatching
    # gives only short runs in any one column, and the drawn Gaussian may cut an outline in two)
    reddish = (R > 190) & (R - G > 90) & (R - B > 90)
    longest = np.array([max((e - s for s, e in _runs(reddish[top_px:b0, c])), default=0) for c in range(W)])
    edges = [(s + e - 1) / 2.0 for s, e in _runs(longest > 40)
             if left1 < s and e < right0 and e - s < 6 * lw]
    red = reddish
    edges_val = [float(ax + bx * e) for e in edges]
    rlw = np.median([e - s for s, e in _runs(red[:, int(edges[0])])]) if edges else lw
    out = []
    for x in at:
        xc = (x - ax) / bx
        # the bar under x: between the nearest edges either side
        lefts = [e for e in edges if e < xc]
        rights = [e for e in edges if e > xc]
        if not lefts or not rights or (min(rights) - max(lefts)) > 1.5 * np.median(np.diff(edges)):
            y0 = (b0 + b1) / 2.0
            out.append({"x": float(x), "y": 0.0, "lo": float(-abs(by) * (lw + 1 + ymis)),
                        "hi": float(abs(by) * (lw + 1 + ymis)), "px": [float(xc), float(y0)],
                        "note": f"no bar at this step size; axis misfit x {xmis:.1f} px, y {ymis:.1f} px"})
            continue
        e0, e1 = max(lefts), min(rights)
        q = (e1 - e0) / 4.0
        tops = {}
        for c in range(int(e0 + q), int(e1 - q) + 1):
            rows = np.where(red[top_px:b0, c])[0]
            if len(rows):
                tops[c] = int(rows[0]) + top_px
        vals, counts = np.unique(list(tops.values()), return_counts=True)
        # the outline is a few rows thick: group neighbouring rows, take the group with most columns
        groups = {}
        for v, n in zip(vals, counts):
            key = next((k for k in groups if abs(k - v) <= 2), v)
            groups[key] = groups.get(key, 0) + n
        key = max(groups, key=groups.get)
        mode = min(v for v in vals if abs(v - key) <= 2)
        cols = [c for c, t in tops.items() if abs(t - key) <= 2]
        counts = np.array([groups[key]])
        runlen = []
        for c in cols:
            r = mode
            while r < b0 and red[r, c]:
                r += 1
            runlen.append(r - mode)
        olw = float(np.median(runlen)) if runlen else float(rlw)
        ytop = mode + olw / 2.0 - 0.5
        share = float(counts[0]) / len(tops)
        y = ay + by * ytop
        dpx = olw / 2.0 + 1.0 + ymis
        out.append({"x": float(x), "y": float(y), "lo": float(y - abs(by) * dpx), "hi": float(y + abs(by) * dpx),
                    "px": [float(xc), float(ytop)], "px_lo": float(ytop + dpx), "px_hi": float(ytop - dpx),
                    "note": (f"bar {ax + bx * e0:.3f}-{ax + bx * e1:.3f} nm; top outline at the most common top row "
                             f"({share:.0%} of columns); axis misfit x {xmis:.1f} px, y {ymis:.1f} px; "
                             f"bin edges read at {', '.join(f'{v:.2f}' for v in edges_val)} nm")})
    return out
