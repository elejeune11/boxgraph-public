"""Fig. 2B (PDF p. 3): relative frequency of h-MRv in group A (open bars) and group B (black bars),
bins 0.5 wide; calibration in _fig2.py (x ticks every 0.5 from 0 to 5; y ticks every 0.05 from 0 to 0.4).

In each bin the black (group B) bar is drawn over the left part of the open (group A) bar, offset to the
left. So:
- group B is read in the columns from 10% to 30% of the bin width (left of where any open bar begins):
  the top is the first ink run, going down, that is solid to the x axis (ink in 95% of the rows below);
  with no black bar there that run is the axis itself, and the height is 0.
- group A is read in the columns from 72% to 92% of the bin width (right of every black bar): the top is
  the first ink run going down that is no longer than 3 line widths (a horizontal outline; the vertical
  median lines and bar sides are longer) and has no ink just below it (the bar is open); with no open
  bar the first run is the axis, height 0; a column whose first ink is neither is skipped. The median
  of the per-column rows is used. The legend (every connected piece of ink ending above the y = 0.33
  level, which no bar reaches) is removed first.
95% interval: half the outline thickness + 2 px + the calibration misfit (+ the spread of the
per-column rows).

Median lines: the columns with ink in at least 30% of the rows between the y = 0.4 tick and y = 0.32
(above every bar) and also within 20 px above the y = 0.2 tick (so not the legend's box, which ends
higher). They form two groups; the one with more ink in that band is the solid line (group B), the
other the dashed line (group A). The median is the group's centre column; 95% interval half its width
+ 2 px + misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

XL = [0.5 * i for i in range(11)]
YL = [0.05 * i for i in range(9)]


def _lib():
    spec = importlib.util.spec_from_file_location("meuwissen2001_fig2", Path(__file__).with_name("_fig2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def bars(image, at, group):
    L = _lib()
    d = L.ink(image)
    cal = L.calibrate(d, XL, YL)
    lw = cal["lw"]
    ax_top = cal["xr"][0]
    axis_row = float(np.mean(cal["xr"]))
    # the legend (lines, boxes, text) is ink whose connected pieces end above the y = 0.33 level, where no
    # bar reaches; it is removed so that it is not taken for a bar top
    lab, n = ndimage.label(d)
    r033 = cal["row"](0.33)
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl[0].stop < r033 and sl[1].start > cal["yc"][-1] + 5:
            d[sl] &= lab[sl] != i
    mis = max(cal["xm"], cal["ym"])
    half = 0.5 * (at[1] - at[0]) if len(at) > 1 else 0.25
    out = []
    for x in at:
        lo_x = x - half
        f0, f1 = (0.10, 0.30) if group == "B" else (0.72, 0.92)
        cols = range(int(round(cal["col"](lo_x + f0 * 2 * half))), int(round(cal["col"](lo_x + f1 * 2 * half))) + 1)
        rows, thick = [], []
        for c in cols:
            for a, b in L.runs(d[: cal["xr"][-1] + 1, c]):
                if a >= ax_top - 2:
                    rows.append(axis_row)
                    thick.append(len(cal["xr"]))
                    break
                if group == "B":
                    if d[a:ax_top, c].mean() >= 0.95:
                        rows.append(float(a))
                        thick.append(0.0)
                        break
                else:
                    # only the first ink met counts; a column where it is not an open bar's outline
                    # (a bar side, a median line) is skipped
                    if b - a + 1 <= 3 * lw and not d[b + 3: b + 3 + lw, c].any():
                        rows.append(0.5 * (a + b))
                        thick.append(b - a + 1)
                    break
        if not rows:
            out.append({"x": float(x), "y": None, "note": "no top found"})
            continue
        row = float(np.median(rows))
        spread = float(np.max(np.abs(np.array(rows) - row)))
        if abs(row - axis_row) < 2:
            note = "no bar in this bin: height 0 (the axis line)"
            hp = 0.5 * len(cal["xr"]) + 2 + mis + spread
        elif group == "B":
            note = f"black bar top (first ink of the solid fill), {len(rows)} columns"
            hp = 2 + mis + spread + 0.5 * lw
            row = row + 0.5 * lw  # the top edge of the fill; the bar's value is the centre of its outline stroke
        else:
            note = f"open bar top outline, {len(rows)} columns, median thickness {np.median(thick):.0f} px"
            hp = 0.5 * float(np.median(thick)) + 2 + mis + spread
        out.append(L.point(cal, x, row, hp, note + f"; row spread {spread:.1f} px"))
    return out


def medians(image, at):
    L = _lib()
    d = L.ink(image)
    cal = L.calibrate(d, XL, YL)
    r04, r032, r02 = int(round(cal["row"](0.4))), int(round(cal["row"](0.32))), int(round(cal["row"](0.2)))
    band = d[r04 + 5: r032, :].mean(axis=0)
    low = d[r02 - 20: r02, :].any(axis=0)
    cand = np.flatnonzero((band >= 0.3) & low)
    cand = cand[cand > cal["yc"][-1] + 10]
    gs = L.groups(cand)
    if len(gs) != 2:
        return [{"x": float(x), "y": None, "note": f"{len(gs)} vertical lines found, not 2"} for x in at]
    ink_amt = [band[g].sum() for g in gs]
    solid = gs[int(np.argmax(ink_amt))]
    dashed = gs[int(np.argmin(ink_amt))]
    mis = max(cal["xm"], cal["ym"])
    out = []
    for x in at:
        g = dashed if round(x) == 1 else solid
        c = float(np.mean(g))
        hp = 0.5 * len(g) + 2 + mis
        v = cal["xa"] + cal["xb"] * c
        h = hp * abs(cal["xb"])
        row = 0.5 * (r04 + r032)
        out.append({"x": float(x), "y": float(v), "lo": float(v - h), "hi": float(v + h), "px": [c, row],
                    "note": f"{'dashed (group A)' if g is dashed else 'solid (group B)'} vertical line, columns "
                            f"{g[0]}-{g[-1]}; calibration {cal['nx']} x ticks, {cal['ny']} y ticks, misfit {mis:.2f} px"})
    return out
