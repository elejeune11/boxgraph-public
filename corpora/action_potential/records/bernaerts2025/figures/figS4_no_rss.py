"""Fig. S4 (MOp): ephys distance (a.u.) of the k-th closest prior simulation against the rank k.
This reading takes the magenta line "From experiment using model without rSS" and its magenta
band (the overlap with the blue band counts for both).

Method: as fig4b_experiment.py (same body; only the constants differ): ticks calibrate the axes, pixels are
classified by nearest PALETTE colour, the line is traced and fitted over +-8 ranks, and the band around it is
returned as bar_lo / bar_hi (the paper does not say what the band shows)."""

import numpy as np
from scipy import ndimage

Y_TICKS = [-1, 0, 1, 2, 3, 4]
X_TICKS = [0, 500, 1000]
SERIES = "N"
LINE = (242, 5, 242)
PALETTE = [  # (rgb, series the colour belongs to); "*" = every series (lines, markers)
    ((247, 247, 247), ""), ((0, 0, 0), ""), ((100, 100, 100), "*"),
    ((20, 35, 215), "*"), ((228, 100, 22), "*"), ((242, 5, 242), "*"),
    ((168, 168, 232), "E"), ((104, 120, 232), "E"),
    ((247, 199, 167), "M"), ((232, 152, 104), "M"),
    ((247, 152, 247), "N"), ((247, 88, 247), "N"),
    ((200, 104, 247), "EN"), ((168, 72, 232), "EN"), ((216, 56, 247), "EN"),
]


def _runs(m):
    idx = np.flatnonzero(m)
    if idx.size == 0:
        return []
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [(g[0], g[-1]) for g in groups]


def _axes(rgb):
    black = rgb.max(axis=2) < 100
    h, w = black.shape
    _, sc, s_top, s_bot = max((b - a, c, a, b) for c in range(w // 2) for a, b in _runs(black[:, c]))
    _, xr, x_left, x_right = max((b - a, r, a, b) for r in range(h // 2, h) for a, b in _runs(black[r, :]))
    scols = [c for c in range(max(0, sc - 25), min(w, sc + 25)) if black[s_top:s_bot, c].mean() > 0.7]
    xrows = [r for r in range(max(0, xr - 25), min(h, xr + 25)) if black[r, x_left:x_right].mean() > 0.7]
    sl, xb = min(scols), max(xrows)
    yt = [0.5 * (a + b) for a, b in _runs(black[:, sl - 14:sl - 3].mean(axis=1) > 0.7)]
    xt = [0.5 * (a + b) for a, b in _runs(black[xb + 3:xb + 14, :].mean(axis=0) > 0.7)]
    yt = [t for t in yt if s_top - 5 <= t <= s_bot + 5]
    if len(yt) != len(Y_TICKS) or len(xt) != len(X_TICKS):
        raise ValueError(f"found {len(yt)} y ticks and {len(xt)} x ticks")
    yr = np.array(sorted(yt, reverse=True))
    xc = np.array(sorted(xt))
    ky, by = np.polyfit(yr, Y_TICKS, 1)
    kx, bx = np.polyfit(xc, X_TICKS, 1)
    ymis = float(np.max(np.abs(ky * yr + by - np.array(Y_TICKS))))
    xmis = float(np.max(np.abs(kx * xc + bx - np.array(X_TICKS))))
    return kx, bx, ky, by, xmis, ymis


def _classify(rgb):
    best = np.full(rgb.shape[:2], np.inf, dtype=np.float32)
    cls = np.zeros(rgb.shape[:2], dtype=np.int16)
    for i, (ref, _) in enumerate(PALETTE):
        d = ((rgb - np.array(ref, dtype=np.float32)) ** 2).sum(axis=2)
        better = d < best
        best[better] = d[better]
        cls[better] = i
    return cls, best


def read(image, at):
    rgb = np.asarray(image, dtype=float)[..., :3]
    kx, bx, ky, by, xmis, ymis = _axes(rgb)
    cls, dist = _classify(rgb)
    line_idx = [i for i, p in enumerate(PALETTE) if p[0] == LINE][0]
    lm = (cls == line_idx) & (dist < 60 ** 2)
    member = np.isin(cls, [i for i, p in enumerate(PALETTE) if p[1] == "*" or SERIES in p[1]])
    lab, n = ndimage.label(ndimage.binary_dilation(lm, structure=np.ones((1, 81), bool)))
    sizes = ndimage.sum(lm, lab, range(1, n + 1))
    line = (lab == 1 + int(np.argmax(sizes))) & lm
    cols = np.flatnonzero(line.any(axis=0))
    unit = abs(ky)
    out = []
    for x in at:
        c0 = int(round((x - bx) / kx))
        if c0 < cols.min() or c0 > cols.max():
            out.append({"x": x, "y": None, "note": "outside the drawn line"})
            continue
        # +-8 ranks; where a grey marker or another line hides the line, widen to +-25 or +-50 ranks
        # (needing columns on both sides) and fit a quadratic instead of a line
        for ranks in (8, 25, 50):
            span = max(2, int(round(ranks / kx)))
            used, rows = [], []
            for c in range(max(0, c0 - span), min(line.shape[1], c0 + span + 1)):
                rr = _runs(line[:, c])
                if rr:
                    a, b = max(rr, key=lambda t: t[1] - t[0])
                    used.append(c)
                    rows.append(0.5 * (a + b))
            if len(used) >= 6 and min(used) < c0 < max(used):
                break
        if len(used) < 6 or not min(used) <= c0 <= max(used):
            out.append({"x": x, "y": None, "note": "line hidden at this x"})
            continue
        deg = 1 if ranks == 8 else 2
        p = np.polyfit(used, rows, deg)
        r = float(np.polyval(p, c0))
        resid = float(np.std(np.array(rows) - np.polyval(p, used)))
        slope = float(np.polyval(np.polyder(p), c0))
        y = ky * r + by
        half = 6 * unit + ymis + abs(slope) * 3 * unit + 2 * resid * unit + 0.005   # line centre +-6 px
        d = {"x": x, "y": float(y), "lo": float(y - half), "hi": float(y + half), "px": [c0, int(round(r))],
             "note": f"misfit x {xmis:.2f}, y {ymis:.4f}"}
        col = ndimage.binary_closing(member[:, c0], structure=np.ones(12, bool))
        band = [(a, b) for a, b in _runs(col) if a - 3 <= r <= b + 3]
        if band:
            a, b = band[0]
            top, bot = ky * a + by, ky * b + by
            e = 6 * unit + ymis   # band edge outline and anti-aliasing
            d.update({"bar_lo": float(bot), "bar_hi": float(top), "bar_lo_outer": float(bot - e),
                      "bar_hi_outer": float(top + e)})
        out.append(d)
    return out
