"""Fig. 4b (p. 5): number of Vd1 dissociation events against Vd1 concentration, filled
squares with standard-deviation bars.

Found in the crop: the y axis is the longest dark vertical line, the x axis the longest dark
horizontal one. The y axis has outward ticks to its left, matched bottom to top to the
printed 0, 1, 2, 3; the x axis is logarithmic with long outward ticks below it, matched left
to right to 0.1, 1, 10, 100 (the shorter minor ticks are left out). A point is a filled square
(dark both across and down for more than twice the stem width); its bar is the dark stem
above and below it, each end at the centre line of its cap.
"""

import numpy as np
from scipy import ndimage

Y_LABELS = [0.0, 1.0, 2.0, 3.0]
X_LABELS = [0.1, 1.0, 10.0, 100.0]


def _runs(v):
    v = np.concatenate([[False], np.asarray(v, bool), [False]])
    d = np.diff(v.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def read(image, at):
    dark = image.max(axis=2) < 130
    H, W = dark.shape
    col_sum = dark.sum(axis=0)
    row_sum = dark.sum(axis=1)
    yc_runs = _runs(col_sum > 0.6 * col_sum.max())
    yc0, yc1 = yc_runs[0][0], yc_runs[0][1] - 1          # the y axis: the leftmost long vertical line
    xr_runs = _runs(row_sum > 0.6 * row_sum.max())
    xr0, xr1 = xr_runs[-1][0], xr_runs[-1][1] - 1        # the x axis: the lowest long horizontal line
    lw = max(yc1 - yc0 + 1, xr1 - xr0 + 1)
    # y ticks: dark run leftwards from the axis line
    ylen = np.zeros(H)
    for r in range(0, xr0 - 2 * lw):
        c = yc0 - 1
        while c >= 0 and dark[r, c]:
            c -= 1
        ylen[r] = yc0 - 1 - c
    yt = [(s + e - 1) / 2.0 for s, e in _runs(ylen > 0.5 * ylen.max())]
    # x ticks: dark run downwards from the axis line
    xlen = np.zeros(W)
    for c in range(yc1 + 2 * lw, W):
        r = xr1 + 1
        while r < H and dark[r, c]:
            r += 1
        xlen[c] = r - (xr1 + 1)
    xt = [(s + e - 1) / 2.0 for s, e in _runs(xlen > 0.75 * xlen.max())]
    if len(yt) != len(Y_LABELS) or len(xt) != len(X_LABELS):
        raise RuntimeError(f"found {len(yt)} y ticks and {len(xt)} x ticks")
    yt = sorted(yt, reverse=True)
    by, ay = np.polyfit(yt, Y_LABELS, 1)
    bx, ax = np.polyfit(xt, np.log10(X_LABELS), 1)
    ymis = float(np.max(np.abs(np.array(yt) - (np.array(Y_LABELS) - ay) / by)))
    xmis = float(np.max(np.abs(np.array(xt) - (np.log10(X_LABELS) - ax) / bx)))

    plot = dark.copy()
    plot[:, : yc1 + 2 * lw] = False
    plot[xr0 - 2 * lw:] = False
    # the stem width: the commonest horizontal run length in the plot
    widths = [e - s for r in range(H) for s, e in _runs(plot[r])]
    stem = int(np.bincount(widths).argmax()) if widths else lw
    k = 2 * stem + 3
    square = ndimage.binary_opening(plot, structure=np.ones((k, k)))
    lab, n = ndimage.label(square)
    out = []
    for i in range(1, n + 1):
        rr, cc = np.where(lab == i)
        cy, cx = rr.mean(), cc.mean()
        side = cc.max() - cc.min() + 1 + (k - 1)
        col = int(round(cx))
        # the stem above and below the square, on the column band through its centre
        band = plot[:, col - stem: col + stem + 1].any(axis=1)
        r = int(cy)
        while r > 0 and band[r - 1]:
            r -= 1
        top = r
        r = int(cy)
        while r < H - 1 and band[r + 1]:
            r += 1
        bot = r
        cap = stem / 2.0

        def yv(p):
            return ay + by * p
        y = yv(cy)
        dpx = 2.0 + ymis
        dend = abs(by) * (stem / 2.0 + 1.0 + ymis)
        out.append({
            "x": float(10 ** (ax + bx * cx)), "y": float(y),
            "lo": float(y - abs(by) * dpx), "hi": float(y + abs(by) * dpx),
            "px": [float(cx), float(cy)], "px_lo": float(cy + dpx), "px_hi": float(cy - dpx),
            "bar_lo": float(yv(bot - cap)), "bar_hi": float(yv(top + cap)),
            "bar_lo_outer": float(yv(bot - cap) - dend), "bar_hi_outer": float(yv(top + cap) + dend),
            "note": (f"square side {side:.0f} px, stem {stem} px; axis misfit x {xmis:.1f} px "
                     f"(log), y {ymis:.1f} px"),
        })
    return sorted(out, key=lambda d: d["x"])
