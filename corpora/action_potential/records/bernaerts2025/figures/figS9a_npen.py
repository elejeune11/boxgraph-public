"""Fig. 3A and its analogues (Figs. S5A-S10A): the model fit error (feature-wise distance, a.u.) of the MAP
simulation for each of the 23 electrophysiological features, one row per feature. This file reads the GREEN
dots (NPE-N) of Figs. S9A and S10A, whose ticks are labelled 0.0, 2.5, 5.0 (otherwise the same as fig3a_npen.py).

x returned = the feature's row, 1 = top row (the feature order differs from panel to panel and is listed in
figures.yaml); y = the fit error. The x axis is calibrated on the tick marks below the axis line, matched to
the printed labels 0, TICK_STEP, 2 TICK_STEP, ... (labels as printed on the panels this file reads). The rows
are the 23 tick marks on the y spine, shifted by the median offset between the whole green dots and their
nearest tick (in some panels the dots sit about one radius below their tick). Dots are found by colour in the
band of each row; the dot radius R is the largest inscribed radius of the green mask. A green dot clipped on the
right by the white background of the trace inset is placed one radius in from its left edge. The green (NPE-N) dots are drawn on top and are whole: a green dot's
centre is the middle of its run of columns. An orange dot partly hidden by the green dot of its row is placed
one dot radius in from its visible edge on the side away from the green dot; an orange dot wholly hidden is
given the green dot's value with an interval of one dot radius. A row with no dot of the series is returned
without a value. The legend dots (with black text to their right) are left out."""

import numpy as np
from scipy import ndimage

SERIES = "green"
TICK_STEP = 2.5
N_FEATURES = 23


def _runs(m):
    idx = np.flatnonzero(m)
    if idx.size == 0:
        return []
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [(g[0], g[-1]) for g in groups]


def _masks(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    orange = (r > 190) & (g > 60) & (g < 160) & (b < 90)
    green = (g > 160) & (r > 100) & (r < 210) & (b < 120)
    return orange, green


def _blobs(mask, min_area):
    lab, n = ndimage.label(mask)
    out = []
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() >= min_area:
            out.append(m)
    return out


def read(image, at):
    rgb = np.asarray(image, dtype=float)[..., :3]
    black = rgb.max(axis=2) < 100
    h, w = black.shape
    # x axis: the longest horizontal black run in the lower half; ticks below it
    _, xr, xl, xrr = max((b - a, r, a, b) for r in range(h // 2, h) for a, b in _runs(black[r, :]))
    xb = max(r for r in range(max(0, xr - 15), min(h, xr + 15)) if black[r, xl:xrr].mean() > 0.7)
    th = max(6, int(0.006 * h))
    ticks = [0.5 * (a + b) for a, b in _runs(black[xb + 2:xb + th, xl:xrr + 1].mean(axis=0) > 0.7)]
    ticks = [t + xl for t in ticks]
    if len(ticks) < 2:
        raise ValueError(f"found {len(ticks)} x ticks")
    labels = [TICK_STEP * i for i in range(len(ticks))]
    kx, bx = np.polyfit(ticks, labels, 1)
    misfit = float(np.max(np.abs(kx * np.array(ticks) + bx - np.array(labels))))
    unit = abs(kx)

    orange, green = _masks(rgb)
    orange[xb - 2:, :] = False
    green[xb - 2:, :] = False
    dtg = ndimage.distance_transform_edt(green)
    R = float(dtg.max())

    def is_legend(cx, cy):
        """a legend dot has its label ("NPE", "NPE-N") just to its right, at its own height"""
        r0, r1 = int(cy - 0.2 * R), int(cy + 0.2 * R) + 1
        c0, c1 = int(cx + 2 * R), int(min(w, cx + 6 * R))
        return c1 > c0 and black[r0:r1, c0:c1].mean() > 0.03

    # rows: the tick marks on the y spine (one per feature)
    _, sc, s_top, s_bot = max((b - a, c, a, b) for c in range(w // 3) for a, b in _runs(black[:, c]))
    sl = min(c for c in range(max(0, sc - 25), sc + 1) if black[s_top:s_bot, c].mean() > 0.7)
    rows = [0.5 * (a + b) for a, b in _runs(black[:, max(0, sl - 25):sl - 3].mean(axis=1) > 0.7)]
    rows = [r for r in rows if s_top <= r <= s_bot]
    if len(rows) != N_FEATURES:
        raise ValueError(f"found {len(rows)} y ticks, expected {N_FEATURES}")
    # the dots of a row sit a fixed offset from its tick: the median offset of the whole green dots
    core = dtg >= 0.9 * R
    lab, n = ndimage.label(core)
    centres = ndimage.center_of_mass(core, lab, range(1, n + 1))
    offs = [cy - min(rows, key=lambda t: abs(t - cy)) for cy, cx in centres]
    offs = [o for o in offs if abs(o) < 1.5 * R]
    shift = float(np.median(offs)) if offs else 0.0
    rows = [r + shift for r in rows]

    def groups_in_row(mask, y0):
        """column runs of `mask` in the band of a row, wider than half a dot, legend dots left out"""
        r0, r1 = int(y0 - 0.8 * R), int(y0 + 0.8 * R) + 1
        band = mask[r0:r1, xl:xrr + 1]
        out_ = []
        for a, b in _runs(band.any(axis=0)):
            if b - a < 0.5 * R:
                continue
            cy = r0 + ndimage.center_of_mass(band[:, a:b + 1])[0]
            if not is_legend(xl + 0.5 * (a + b), cy):
                out_.append((xl + a, xl + b))
        return out_

    out = []
    for j, y0 in enumerate(rows, start=1):
        gg = groups_in_row(green, y0)
        gx, gnote, ghalf = None, "", 3 * unit + misfit + 0.01
        if gg:
            a, b = max(gg, key=lambda t: t[1] - t[0])
            if b - a + 1 >= 2 * R - 3:
                gx, gnote = 0.5 * (a + b), "whole"   # green dots are drawn on top
            else:   # clipped on the right by the white background of the trace inset
                gx, gnote, ghalf = a + R, "clipped on the right; centre one radius in from its left edge", \
                    5 * unit + misfit + 0.01
        if SERIES == "green":
            if gx is None:
                continue   # no green dot in this row (not plotted)
            gval = kx * gx + bx
            out.append({"x": float(j), "y": float(gval), "lo": float(gval - ghalf), "hi": float(gval + ghalf),
                        "px": [int(gx), int(y0)], "note": f"{gnote}; R {R:.0f} px; misfit {misfit:.3f}"})
            continue
        groups = groups_in_row(orange, y0)
        if not groups:
            if gx is None:
                continue   # no dot in this row

            gval = kx * gx + bx
            half = R * unit + misfit + 0.01
            out.append({"x": float(j), "y": float(gval), "lo": float(gval - half), "hi": float(gval + half),
                        "px": [int(gx), int(y0)], "note": "orange dot wholly hidden by the green dot"})
            continue
        gy = y0
        if gx is None:
            gx = -1e9   # no green dot: the orange dot is whole
        a, b = min(groups, key=lambda t: abs(0.5 * (t[0] + t[1]) - gx))
        width = b - a + 1
        if width >= 2 * R - 3 and (a > gx + R - 2 or b < gx - R + 2):
            cx, note, half = 0.5 * (a + b), "whole", 3 * unit + misfit + 0.01
        elif 0.5 * (a + b) < gx:
            cx, note, half = a + R, "partly hidden; centre one radius in from its left edge", 5 * unit + misfit + 0.01
        else:
            cx, note, half = b - R, "partly hidden; centre one radius in from its right edge", 5 * unit + misfit + 0.01
        y = kx * cx + bx
        out.append({"x": float(j), "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [int(cx), int(gy)], "note": f"{note}; R {R:.0f} px; misfit {misfit:.3f}"})
    return out
