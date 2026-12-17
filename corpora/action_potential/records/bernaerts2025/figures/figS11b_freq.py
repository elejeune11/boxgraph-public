"""Fig. S11B: summed over the MOp neurons, how often each electrophysiological feature was among the five
most constraining ones (stacked bars, shaded by the order of selection, 1st to 5th); same code as figS11a_freq.py. This reading takes the total height of each stacked bar.

x returned = the bar's position from the left (1 = leftmost; the feature names are listed in figures.yaml);
y = the frequency. The y axis is calibrated on the tick marks left of the y spine, matched to the printed labels
in Y_TICKS. The bars are found at the x tick marks below the axis; a bar's top is the first row, from the top,
of the run of red-shaded pixels that reaches down to the axis in the central half of the bar (the black inset
trace is not red and is left out). The split into shades (1st ... 5th) is not read."""

import numpy as np

Y_TICKS = [0, 200, 400]


def _runs(m):
    idx = np.flatnonzero(m)
    if idx.size == 0:
        return []
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [(g[0], g[-1]) for g in groups]


def read(image, at):
    rgb = np.asarray(image, dtype=float)[..., :3]
    black = rgb.max(axis=2) < 100
    h, w = black.shape
    _, sc, s_top, s_bot = max((b - a, c, a, b) for c in range(w // 3) for a, b in _runs(black[:, c]))
    _, xr, xl, xrr = max((b - a, r, a, b) for r in range(h // 2, h) for a, b in _runs(black[r, :]))
    sl = min(c for c in range(max(0, sc - 25), sc + 1) if black[s_top:s_bot, c].mean() > 0.7)
    xt_rows = [r for r in range(max(0, xr - 25), min(h, xr + 25)) if black[r, xl:xrr].mean() > 0.7]
    xa_top, xb = min(xt_rows), max(xt_rows)
    yt = [0.5 * (a + b) for a, b in _runs(black[:, max(0, sl - 25):sl - 3].mean(axis=1) > 0.7)]
    yt = [t for t in yt if s_top - 5 <= t <= xb + 5]
    if len(yt) != len(Y_TICKS):
        raise ValueError(f"found {len(yt)} y ticks, expected {len(Y_TICKS)}")
    yr = np.array(sorted(yt, reverse=True))
    ky, by = np.polyfit(yr, Y_TICKS, 1)
    misfit = float(np.max(np.abs(ky * yr + by - np.array(Y_TICKS))))
    xt = [0.5 * (a + b) for a, b in _runs(black[xb + 3:xb + 25, :].mean(axis=0) > 0.7)]
    xt = [t for t in xt if t > sl + 10]   # leave out the y tick label "0", which reaches below the axis
    if len(xt) < 2:
        raise ValueError("no x ticks")
    pitch = float(np.median(np.diff(xt)))
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    red = (r > 90) & (r - b > 30) & ~black
    out = []
    for j, c in enumerate(xt, start=1):
        c0, c1 = int(c - 0.2 * pitch), int(c + 0.2 * pitch) + 1
        tops = []
        for cc in range(c0, c1):
            runs = [(a_, b_) for a_, b_ in _runs(red[:xa_top, cc]) if b_ >= xa_top - 6]
            if runs:
                tops.append(runs[-1][0])
        if not tops:
            out.append({"x": float(j), "y": 0.0, "lo": float(-3 * abs(ky) - misfit),
                        "hi": float(3 * abs(ky) + misfit), "px": [int(c), int(xa_top)], "note": "no bar"})
            continue
        top = float(np.median(tops))
        y = ky * top + by
        half = 3 * abs(ky) + misfit + float(np.std(tops)) * abs(ky)
        out.append({"x": float(j), "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [int(c), int(top)], "note": f"misfit {misfit:.4f}"})
    return out
