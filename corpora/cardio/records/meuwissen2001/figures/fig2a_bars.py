"""Fig. 2A (PDF p. 3): the open histogram bars (number of target vessels per 0.5-wide h-MRv bin), read
at the bin centres. Calibration in _fig2.py.

A bar's top is the topmost ink run in the bin's centre column that runs across the whole bin (ink
within +- 3 rows in at least 95% of the columns between the bin edges, the columns at the centre +-
half the spacing of the read positions) and below which both bin edges carry ink in at least 95% of the
rows down to the x axis: the vertical sides of an open bar. The normal curve and the inset cross some
bins' columns but are neither flat across a bin nor have such sides under them. A bin with no such run has no bar: its height is read
as 0 (the axis line). The value is the centre row of the top outline; 95% interval: half the outline
thickness + 2 px + the calibration misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np


def _lib():
    spec = importlib.util.spec_from_file_location("meuwissen2001_fig2", Path(__file__).with_name("_fig2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def bar_tops(image, at, xlabels, ylabels):
    L = _lib()
    d = L.ink(image)
    cal = L.calibrate(d, xlabels, ylabels)
    ax_top = cal["xr"][0]
    half = 0.5 * (at[1] - at[0]) if len(at) > 1 else 0.25
    out = []
    for x in at:
        c = int(round(cal["col"](x)))
        cl, cr = int(round(cal["col"](x - half))), int(round(cal["col"](x + half)))
        edge_l = d[:, max(cl - 8, 0): cl + 9].any(axis=1)
        edge_r = d[:, max(cr - 8, 0): cr + 9].any(axis=1)
        found = None
        for a, b in L.runs(d[: ax_top - 2, c]):
            if b - a > 4 * cal["lw"]:
                continue
            lo = b + 3
            if lo >= ax_top:
                continue
            across = d[max(a - 3, 0): b + 4, cl:cr + 1].any(axis=0).mean()
            if across >= 0.95 and edge_l[lo:ax_top].mean() >= 0.95 and edge_r[lo:ax_top].mean() >= 0.95:
                found = (a, b)
                break
        mis = max(cal["xm"], cal["ym"])
        if found is None:
            row = float(np.mean(cal["xr"]))
            out.append(L.point(cal, x, row, 0.5 * cal["lw"] + 2 + mis, "no bar in this bin: height 0 (the axis line)"))
        else:
            a, b = found
            row = 0.5 * (a + b)
            out.append(L.point(cal, x, row, 0.5 * (b - a + 1) + 2 + mis, f"bar top outline rows {a}-{b}"))
    return out


def read(image, at):
    return bar_tops(image, at, [0.25 * i for i in range(21)], [5.0 * i for i in range(9)])
