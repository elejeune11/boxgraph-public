"""Fig. S3 (p. 41): 24 small panels, one row per optimizer (Nelder-Mead, Powell, BFGS, Newton-CG,
L-BFGS-B, TNC, COBYLA, SLSQP, top to bottom) and one column per measure (time in s; relative volume
error; absolute alignment error, left to right), against bifurcation depth. Blue: the optimizer's mean;
orange: brute-force grid search; shading +-1 SD (caption; not read).

Each reading is one panel, cropped on its own (see figures.yaml); the wrapper file's name says which panel
and colour: figs3_<measure>_<optimizer>_<opt|brute>.py.

Calibration: frame lines (dark < 110, runs over 45 % of the crop). y ticks: dark runs of at least 10 of
the 15 px left of the frame; each panel has exactly two, matched to the two printed labels listed in
YLABELS (bottom first). With two ticks the axis fit has no misfit to measure; the 0.5 px floor of
_common.Axis is used, and the note says so. x ticks: the dark runs below the frame, matched to 0, 5, 10,
... from the left (4 or 5 ticks, as printed). Lines traced by colour (within 50 of the plotting library's
standard blue or orange; the pale shadings are about 130 away) from a seed at depth 5 (or SEEDS), the lowest
matching run there (legend swatches sit at the top of the panel), bridging gaps up to 40 px (where the
other colour's line is drawn over it). See _curves.py.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
import _curves as K  # noqa: E402

BLUE, ORANGE = (31, 119, 180), (255, 127, 14)
ROWS = ["nm", "powell", "bfgs", "newtoncg", "lbfgsb", "tnc", "cobyla", "slsqp"]
YLABELS = {  # printed tick labels, bottom then top, per measure, per row
    "time": [(0, 0.005), (0, 0.01), (0, 0.02), (0, 0.05), (0, 0.05), (0, 0.01), (0, 0.002), (0, 0.005)],
    "volerr": [(0, 0.002), (0, 0.02), (0, 0.002), (0, 0.1), (0, 0.02), (0, 0.02), (0, 0.01), (0, 0.005)],
    "alignerr": [(0, 0.2), (0, 0.5), (0, 0.2), (0, 2), (0, 1), (0, 1), (0, 0.5), (0, 0.5)],
}
# Seeds other than depth 5, where the blue line is hidden there (under the orange line or the x axis)
SEEDS = {("alignerr", "bfgs", "opt"): 0, ("volerr", "nm", "opt"): 0}


def _axes(image, measure, row):
    rows, cols = C.frame(image, 110, 0.45)
    yc, xr = cols[0], rows[-1]
    yt = [t[0] for t in C.ticks_on_vertical(image, yc[1], yc[2], "out", 15, 0, xr[2] + 20, 110, 10)]
    if len(yt) != 2:
        raise RuntimeError(f"expected 2 y ticks, found {yt}")
    lo, hi = YLABELS[measure][ROWS.index(row)]
    ax_y = C.Axis(sorted(yt, reverse=True), [lo, hi])
    xt = [t[0] for t in C.ticks_on_horizontal(image, xr[1], xr[2], "out", 15, yc[2] + 3, cols[-1][1], 110, 10)]
    if len(xt) not in (4, 5):
        raise RuntimeError(f"expected 4 or 5 x ticks, found {xt}")
    ax_x = C.Axis(xt, [5 * k for k in range(len(xt))])
    box = (yc[2] + 1, rows[0][2] + 1, cols[-1][1], xr[1])
    return ax_x, ax_y, box


def read_named(image, at, filename):
    _, measure, row, which = os.path.splitext(os.path.basename(filename))[0].split("_")
    ax_x, ax_y, box = _axes(image, measure, row)
    seed = SEEDS.get((measure, row, which), 5)
    out = K.read_traced(image, at, ax_x, ax_y, box, BLUE if which == "opt" else ORANGE, 50, seed,
                        pick="lowest", max_gap=40)
    for p in out:
        if p.get("y") is not None:
            p["note"] = (p.get("note", "") + "; two y ticks: the y misfit is the 0.5 px floor").lstrip("; ")
    return out
