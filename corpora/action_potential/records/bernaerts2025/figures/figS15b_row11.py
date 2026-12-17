"""Fig. S15B: heat-map row 11 (tau_max); Z-scored rank-2 sRRR-predicted parameter value averaged over a V1 family or cell type.

Method: as the Fig. 7 heat-map readings (fig7a_row01.py), except that the crop holds both panels (A above B),
so that a column left white in panel B (Vip Igfbp6 Pltp, as the caption says) keeps its place: the columns are
the runs of cell pixels in panel A, and the reading takes panel PANEL's cells at those columns. Each panel is
calibrated on its own colour bar and its ticks (CBAR_TICKS, top to bottom). A white cell has no value and is
left out. x returned = the column, 1 = leftmost."""

import numpy as np

PANEL = 1        # 0 = A (MAP estimates), 1 = B (sRRR predictions)
ROW = 11            # heat-map row, 1 = top
N_ROWS = 14
CBAR_TICKS = [1.0, 0.5, 0.0, -0.5, -1.0]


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
    rows = _runs(ink.mean(axis=1) > 0.3, 10)
    if len(rows) != 2 * N_ROWS:
        raise ValueError(f"found {len(rows)} heat-map rows, expected {2 * N_ROWS}")
    prow = rows[PANEL * N_ROWS:(PANEL + 1) * N_ROWS]
    top, bot = prow[0][0], prow[-1][1]
    arow = rows[:N_ROWS]
    # colour bar of this panel: the rightmost column run that is ink over the panel's rows
    tall = ink[top:bot + 1].mean(axis=0) > 0.8
    cb0, cb1 = _runs(tall, 10)[-1]
    colr = [r for r in range(max(0, top - 60), min(h, bot + 60)) if ink[r, cb0 + 2:cb1 - 1].mean() > 0.9]
    ct, cbm = min(colr), max(colr)
    prof = np.median(rgb[ct:cbm + 1, cb0 + 3:cb1 - 2], axis=1)
    win = black[max(0, top - 60):min(h, bot + 60), cb1 + 1:cb1 + 25]
    ticks = [max(0, top - 60) + 0.5 * (a + b) for a, b in _runs(win.mean(axis=1) > 0.6)]
    if len(ticks) != len(CBAR_TICKS):
        raise ValueError(f"found {len(ticks)} colour-bar ticks, expected {len(CBAR_TICKS)}")
    k, b0 = np.polyfit(ticks, CBAR_TICKS, 1)
    misfit = float(np.max(np.abs(k * np.array(ticks) + b0 - np.array(CBAR_TICKS))))
    vals = k * np.arange(ct, cbm + 1) + b0

    cells = ink.copy()
    cells[:, cb0 - 5:] = False
    cols = _runs(cells[arow[0][0]:arow[-1][1] + 1].mean(axis=0) > 0.6, 10)   # columns of panel A
    r0, r1 = prow[ROW - 1]
    out = []
    edge = 2 + len(vals) // 100
    for j, (c0, c1) in enumerate(cols, start=1):
        qh, qw = (r1 - r0) // 4, (c1 - c0) // 4
        patch = rgb[r0 + qh:r1 - qh + 1, c0 + qw:c1 - qw + 1].reshape(-1, 3)
        col = np.median(patch, axis=0)
        if col.min() >= 250:
            continue   # a white (empty) cell
        d = np.sqrt(((prof - col) ** 2).sum(axis=1))
        i = int(np.argmin(d))
        near = np.flatnonzero(d <= d[i] + 6)
        lo = min(float(vals[near].min()), vals[i]) - misfit
        hi = max(float(vals[near].max()), vals[i]) + misfit
        note = f"colour ({col[0]:.0f},{col[1]:.0f},{col[2]:.0f}), distance {d[i]:.1f}"
        if near.min() <= edge:
            hi = float(vals[0]) + 5
            note += "; saturated at the top of the colour bar (value at least this)"
        if near.max() >= len(vals) - 1 - edge:
            lo = float(vals[-1]) - 5
            note += "; saturated at the bottom of the colour bar (value at most this)"
        out.append({"x": float(j), "y": float(vals[i]), "lo": float(lo), "hi": float(hi),
                    "px": [int(0.5 * (c0 + c1)), int(0.5 * (r0 + r1))], "note": note})
    return out
