"""Fig. S14C (V1 dataset): the 14 per-parameter R2 of the rank-2 sRRR model, black filled circles, one per
model parameter, ordered on the x axis (r_SS, C, g_M, g_Kd, tau_max, g_Kv3.1, E_leak, tau, g_Na, g_L, V_T, I,
R_input, g_Nat). x is the position (1..14) of a point from the left; y is calibrated on the four y ticks
0.0, 0.2, 0.4, 0.6. Same method as fig6c_r2."""

import numpy as np
from scipy import ndimage

TICK_LABELS = [0.0, 0.2, 0.4, 0.6]  # bottom to top, as printed beside the ticks


def _runs(mask_1d):
    idx = np.flatnonzero(mask_1d)
    if idx.size == 0:
        return []
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [(g[0], g[-1]) for g in groups]


def read(image, at):
    gray = np.asarray(image, dtype=float)[..., :3].mean(axis=2)
    dark = gray < 128
    h, w = dark.shape

    # y spine: the column, in the left third, with the longest vertical run of dark pixels
    best = (0, None)
    for c in range(w // 3):
        for a, b in _runs(dark[:, c]):
            if b - a > best[0]:
                best = (b - a, (c, a, b))
    spine_c = best[1][0]
    cols = [c for c in range(max(0, spine_c - 30), min(w, spine_c + 30))
            if any(b - a > 0.8 * best[0] for a, b in _runs(dark[:, c]))]
    spine_left, spine_right = min(cols), max(cols)

    # y ticks: rows where a window just left of the spine is dark across most of its width
    win = dark[:, max(0, spine_left - 30):spine_left - 4]
    tick_rows = [0.5 * (a + b) for a, b in _runs(win.mean(axis=1) > 0.8)]
    if len(tick_rows) != len(TICK_LABELS):
        raise ValueError(f"found {len(tick_rows)} y ticks, expected {len(TICK_LABELS)}")
    rows = np.array(sorted(tick_rows, reverse=True))  # bottom first
    vals = np.array(TICK_LABELS)
    k, b0 = np.polyfit(rows, vals, 1)
    misfit = float(np.max(np.abs(k * rows + b0 - vals)))

    # markers: centres of the inscribed discs of dark blobs much thicker than lines and text
    region = dark.copy()
    region[:, :spine_right + 8] = False
    dt = ndimage.distance_transform_edt(region)
    rmax = dt.max()
    core = dt >= 0.6 * rmax
    lab, n = ndimage.label(core)
    pts = []
    for i in range(1, n + 1):
        m = lab == i
        flat = np.argmax(np.where(m, dt, -1))
        r, c = np.unravel_index(flat, dt.shape)
        pts.append((c, r, dt[r, c]))
    pts.sort()
    out = []
    unit = abs(k)  # R2 per pixel
    for j, (c, r, rad) in enumerate(pts, start=1):
        y = k * r + b0
        half = 2 * (3 * unit) + misfit + 0.002  # centre to +-3 px, calibration misfit, rounding of the plot
        out.append({"x": float(j), "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [int(c), int(r)], "note": f"marker radius {rad:.0f} px; misfit {misfit:.4f}"})
    return out
