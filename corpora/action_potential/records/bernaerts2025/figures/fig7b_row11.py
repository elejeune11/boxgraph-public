"""Fig. 7B: heat-map row 11 (tau_max); Z-scored rank-2 sRRR-predicted parameter value averaged over a family or a cell type.

Method (the same for every heat-map row read in this record; only ROW, N_ROWS and the ticks differ): the colour
bar is the tallest narrow coloured block at the right; its value scale is calibrated on the black tick marks to
its right, matched to the printed labels CBAR_TICKS (top to bottom). Its colour profile is the median colour of
each of its rows. The heat-map cells are the coloured blocks left of the colour bar, separated by white grid
lines: rows and columns are the runs of cell pixels. Each cell's colour is the median of its central half; its
value is the colour-bar value whose colour is nearest, and its interval spans every colour-bar row whose colour
is within a small distance of the nearest one (the colour-quantization of the plot). A cell whose colour matches
the end of the colour bar is saturated: the plot clips values beyond it, so its interval is open on that side
(given here as 5 units beyond the end). x returned = the column, 1 = leftmost."""

import numpy as np

ROW = 11            # which heat-map row this reading returns, 1 = top
N_ROWS = 13
CBAR_TICKS = [1.0, 0.5, 0.0, -0.5, -1.0]   # printed colour-bar labels, top to bottom


def _runs(m, min_len=1):
    idx = np.flatnonzero(m)
    if idx.size == 0:
        return []
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [(g[0], g[-1]) for g in groups if g[-1] - g[0] + 1 >= min_len]


def read(image, at):
    rgb = np.asarray(image, dtype=float)[..., :3]
    h, w = rgb.shape[:2]
    black = rgb.max(axis=2) < 90
    ink = (rgb.min(axis=2) < 245) & ~black
    # colour bar: the rightmost column run of ink that is tall (> 80 % of the height)
    tall = ink.mean(axis=0) > 0.8
    bars = _runs(tall, 10)
    cb0, cb1 = bars[-1]
    colr = [r for r in range(h) if ink[r, cb0 + 2:cb1 - 1].mean() > 0.9]
    ct, cbm = min(colr), max(colr)
    prof = np.median(rgb[ct:cbm + 1, cb0 + 3:cb1 - 2], axis=1)
    # colour-bar ticks: short black runs just right of the bar
    win = black[:, cb1 + 1:cb1 + 25]
    ticks = [0.5 * (a + b) for a, b in _runs(win.mean(axis=1) > 0.6)]
    if len(ticks) != len(CBAR_TICKS):
        raise ValueError(f"found {len(ticks)} colour-bar ticks, expected {len(CBAR_TICKS)}")
    k, b0 = np.polyfit(ticks, CBAR_TICKS, 1)
    misfit = float(np.max(np.abs(k * np.array(ticks) + b0 - np.array(CBAR_TICKS))))
    vals = k * np.arange(ct, cbm + 1) + b0

    # heat-map cells
    cells = ink.copy()
    cells[:, cb0 - 5:] = False
    rows = _runs(cells.mean(axis=1) > 0.3, 10)
    if len(rows) != N_ROWS:
        raise ValueError(f"found {len(rows)} heat-map rows, expected {N_ROWS}")
    r0, r1 = rows[ROW - 1]
    cols = _runs(cells[r0:r1 + 1].mean(axis=0) > 0.6, 10)
    out = []
    for j, (c0, c1) in enumerate(cols, start=1):
        qh, qw = (r1 - r0) // 4, (c1 - c0) // 4
        col = np.median(rgb[r0 + qh:r1 - qh + 1, c0 + qw:c1 - qw + 1].reshape(-1, 3), axis=0)
        d = np.sqrt(((prof - col) ** 2).sum(axis=1))
        i = int(np.argmin(d))
        near = np.flatnonzero(d <= d[i] + 6)
        lo, hi = float(vals[near].min()), float(vals[near].max())
        lo, hi = min(lo, vals[i]) - misfit, max(hi, vals[i]) + misfit
        note = f"colour ({col[0]:.0f},{col[1]:.0f},{col[2]:.0f}), distance {d[i]:.1f}"
        edge = 2 + len(vals) // 100
        if near.min() <= edge:          # top of the bar: saturated high
            hi = float(vals[0]) + 5
            note += "; saturated at the top of the colour bar (value at least this)"
        if near.max() >= len(vals) - 1 - edge:   # bottom: saturated low
            lo = float(vals[-1]) - 5
            note += "; saturated at the bottom of the colour bar (value at most this)"
        out.append({"x": float(j), "y": float(vals[i]), "lo": float(lo), "hi": float(hi),
                    "px": [int(0.5 * (c0 + c1)), int(0.5 * (r0 + r1))], "note": note})
    return out
