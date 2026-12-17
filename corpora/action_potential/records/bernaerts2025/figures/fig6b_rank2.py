"""Fig. 6B: cross-validated R2 of the sRRR model against the number of selected genes. This reading takes
the navy line (rank 2, "sRRR, r=2"). Axes are calibrated on the tick marks found in the image: y ticks
0.0, 0.2, 0.4 left of the y spine, x ticks 0, 20, 40, 60, 80 below the x axis line (labels as printed).
The curve is the largest connected navy component (line plus markers; the navy legend letters are separate
components). At each requested x the curve row is the centre of the navy pixels in the columns within
+-0.4 genes; columns hidden by the black dashed line at 25 genes are skipped."""

import numpy as np
from scipy import ndimage

Y_TICKS = [0.0, 0.2, 0.4]          # bottom to top
X_TICKS = [0, 20, 40, 60, 80]      # left to right


def _color_mask(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (b > 90) & (r < 70) & (g < 70)          # navy (0, 0, 128)


def _runs(mask_1d):
    idx = np.flatnonzero(mask_1d)
    if idx.size == 0:
        return []
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [(g[0], g[-1]) for g in groups]


def _axes(rgb):
    black = rgb.max(axis=2) < 90
    h, w = black.shape
    # y spine: longest vertical black run; x axis: longest horizontal black run
    best_v = max(((b - a, c, a, b) for c in range(w) for a, b in _runs(black[:, c])))
    _, sc, s_top, s_bot = best_v
    best_h = max(((b - a, r, a, b) for r in range(h) for a, b in _runs(black[r, :])))
    _, xr, x_left, x_right = best_h
    scols = [c for c in range(max(0, sc - 20), min(w, sc + 20)) if black[s_top:s_bot, c].mean() > 0.8]
    sl = min(scols)
    xrows = [r for r in range(max(0, xr - 20), min(h, xr + 20)) if black[r, x_left:x_right].mean() > 0.8]
    xb = max(xrows)
    ywin = black[:, max(0, sl - 25):sl - 3]
    yt = [0.5 * (a + b) for a, b in _runs(ywin.mean(axis=1) > 0.9)]
    xwin = black[xb + 3:xb + 25, :]
    xt = [0.5 * (a + b) for a, b in _runs(xwin.mean(axis=0) > 0.9)]
    if len(yt) != len(Y_TICKS) or len(xt) != len(X_TICKS):
        raise ValueError(f"found {len(yt)} y ticks and {len(xt)} x ticks")
    yrows = np.array(sorted(yt, reverse=True))
    ky, by = np.polyfit(yrows, Y_TICKS, 1)
    kx, bx = np.polyfit(np.array(sorted(xt)), X_TICKS, 1)
    ymis = float(np.max(np.abs(ky * yrows + by - np.array(Y_TICKS))))
    xmis = float(np.max(np.abs(kx * np.array(sorted(xt)) + bx - np.array(X_TICKS))))
    return kx, bx, ky, by, xmis, ymis, black


def read(image, at):
    rgb = np.asarray(image, dtype=float)[..., :3]
    kx, bx, ky, by, xmis, ymis, black = _axes(rgb)
    mask = _color_mask(rgb)
    # bridge the gap the black dashed line cuts in the curve: label after a horizontal dilation
    bridged = ndimage.binary_dilation(mask, structure=np.ones((1, 61), bool))
    lab, n = ndimage.label(bridged)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    curve = (lab == (1 + int(np.argmax(sizes)))) & mask
    cols = np.flatnonzero(curve.any(axis=0))
    out = []
    half_cols = int(round(0.4 / kx))
    for x in at:
        c0 = (x - bx) / kx
        if c0 < cols.min() or c0 > cols.max():
            out.append({"x": x, "y": None, "note": "outside the drawn curve"})
            continue
        for span in (half_cols, 4 * half_cols):   # widen to +-1.6 genes where the dashed line hides the curve
            rows, used = [], []
            for c in range(int(round(c0)) - span, int(round(c0)) + span + 1):
                rr = np.flatnonzero(curve[:, c])
                if rr.size == 0 or black[:, c].sum() > 200:   # hidden by the dashed line
                    continue
                runs = _runs(curve[:, c])
                a, b = max(runs, key=lambda t: t[1] - t[0])
                rows.append(0.5 * (a + b))
                used.append(c)
            if len(used) >= 8:
                break
        if not rows:
            out.append({"x": x, "y": None, "note": "curve hidden at this x"})
            continue
        if len(used) > 1:
            p = np.polyfit(used, rows, 1)
            r = float(np.polyval(p, c0))
        else:
            r = rows[0]
        y = ky * r + by
        half = 4 * abs(ky) + ymis + abs(np.polyfit(used, rows, 1)[0] if len(used) > 1 else 0) * 2 * abs(ky) + 0.002
        out.append({"x": x, "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [int(round(c0)), int(round(r))],
                    "note": f"{len(used)} columns; misfit x {xmis:.3f}, y {ymis:.4f}"})
    return out
