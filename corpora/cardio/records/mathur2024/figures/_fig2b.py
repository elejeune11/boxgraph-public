"""Shared reading code for Fig 2B of mathur2024 (PDF p. 8): vessel (yellow) and tissue (red)
oxygenation, normalized to inlet, against vessel coverage, one point per image joined by lines.

The panel is vector art (crisp at 900 dpi). Only the printed tick labels are typed in.

Calibration
  axes     dark ink (all channels < 110). The x axis is the lowest group of rows with dark ink over half
           the width; the y axis the leftmost group of columns with dark ink over 30% of the height.
  x ticks  dark columns in a band 3-30 px below the x axis, grouped, matched left to right to the labels
           0, 20, 40, 60, 80; straight-line fit, largest misfit reported.
  y ticks  dark rows in a band 3-30 px left of the y axis, grouped, matched bottom to top to 0.0, 0.5, 1.0.
Curves
  yellow: R > 200, 130 < G < 225, B < 110; red: R > 190, G < 120, B < 100 (the legend words lie at
  coverage < 8 and are never read). At an x position, the curve's pixels in the columns within 2 px
  are collected. The value is the middle of the inked rows; the interval spans every inked row there
  (spikes of neighbouring images included), widened by the calibration misfit. Where the trace in
  those columns spans more than one run of rows, the note says so.
"""

import numpy as np


def _c():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("mathur2024_common", Path(__file__).with_name("_common.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def calibrate(img):
    c = _c()
    d = c.dark(img)
    H, W = d.shape
    xr = c.groups(np.flatnonzero(d.sum(1) > 0.5 * W))[-1]
    # the y axis: the first tall dark column group that meets the x axis line (the rotated axis title does not)
    yc = [g for g in c.groups(np.flatnonzero(d.sum(0) > 0.3 * H)) if d[xr[0] - 3: xr[-1] + 1, g].any()][0]
    x0 = max(yc[0] - 8, 0)   # only columns from the y axis rightward: the '0.0' label sits left of it
    band = d[xr[-1] + 3: xr[-1] + 30, x0:]
    xt = [x0 + v for v in c.centers(np.flatnonzero(band.any(axis=0)), gap=2)]
    xl = [0, 20, 40, 60, 80]
    if len(xt) != len(xl):
        raise ValueError(f"x ticks: {xt}")
    band = d[: xr[-1] + 4, max(yc[0] - 30, 0): yc[0] - 3]   # rows below the x axis hold the x labels
    yt = sorted(c.centers(np.flatnonzero(band.any(axis=1)), gap=2), reverse=True)
    yl = [0.0, 0.5, 1.0]
    if len(yt) != len(yl):
        raise ValueError(f"y ticks: {yt}")
    ax, bx, mx = c.fit(xt, xl)
    ay, by, my = c.fit(yt, yl)
    return {"ax": ax, "bx": bx, "mx": mx, "ay": ay, "by": by, "my": my, "xr": xr, "yc": yc, "c": c}


def read_series(img, at, colour):
    cal = calibrate(img)
    c = cal["c"]
    rgb = img[..., :3].astype(int)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if colour == "yellow":
        mask = (R > 200) & (G > 130) & (G < 225) & (B < 110)
    else:
        mask = (R > 190) & (G < 120) & (B < 100)
    mask[cal["xr"][0] - 2:, :] = False
    out = []
    for x in at:
        col = (x - cal["ax"]) / cal["bx"]
        c0, c1 = int(round(col)) - 2, int(round(col)) + 2
        rows = np.flatnonzero(mask[:, c0: c1 + 1].any(axis=1))
        if len(rows) == 0:
            out.append({"x": x, "y": None, "note": "no trace of this colour at this coverage"})
            continue
        runs = c.groups(rows, gap=3)
        top, bot = float(rows[0]), float(rows[-1])
        mid = (top + bot) / 2.0
        e = cal["my"] + 1.0
        y = cal["ay"] + cal["by"] * mid
        lo = cal["ay"] + cal["by"] * (bot + e)
        hi = cal["ay"] + cal["by"] * (top - e)
        note = f"{len(runs)} run(s) of trace rows {top:.0f}-{bot:.0f}; misfit x {cal['mx']:.1f} px, y {cal['my']:.1f} px"
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(col), mid],
                    "px_lo": top - e, "px_hi": bot + e, "note": note})
    return out
