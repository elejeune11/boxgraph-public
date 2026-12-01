"""Shared reader for one coloured curve (a band of overlapping markers) on a chart with a log
or linear x axis (Fig. 2C, SI Fig. S13).

From the image only: the y calibration as in _box.py (tick marks left of the y axis matched to
the printed labels); the x calibration from the long tick marks under the x axis matched in
order to the printed labels the caller gives; the curve by tracing the colour band from a seed
near its left end (column by column, the run nearest the previous one), so a legend marker of
the same colour is never taken.  Each value is the band's centre in that column; its 95%
interval is the band's half-thickness plus the calibration misfit.
"""
import importlib.util
import math
from pathlib import Path

import numpy as np


def _box():
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def x_calibration(im, cal, axis, x_labels, x_scale):
    B = _box()
    d = B._dark(im)
    xr = int(cal["x_row"])
    # the bottom of the x axis line
    r1 = xr
    while r1 + 1 < d.shape[0] and d[r1 + 1, axis[1] + 40]:
        r1 += 1
    lens = {c: B._run_from(d[r1 + 1:, c]) for c in range(axis[0], cal["x_end"])}
    ticks = []
    for g in B._groups([c for c, n in lens.items() if n >= 3]):
        # a long tick next to a short one forms one group: keep the columns of the longest run
        top_n = max(lens[c] for c in g)
        core = [c for c in g if lens[c] >= 0.7 * top_n]
        if core[-1] - core[0] + 1 <= 16:
            ticks.append(((core[0] + core[-1]) / 2 + 0.5, top_n))
    longest = max(n for _, n in ticks)
    major = [p for p, n in ticks if n >= 0.7 * longest]
    if len(major) != len(x_labels):
        raise ValueError(f"found {len(major)} long x ticks {major}, expected {len(x_labels)}")
    v = np.array([math.log10(x) if x_scale == "log10" else x for x in x_labels], float)
    p = np.array(major)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs(p - (v - a) / b)))
    return dict(a=a, b=b, misfit=max(mis, 0.5), n=len(major))


def read(im, y_labels, x_labels, at, colour, seed_x, y_scale="linear", x_scale="log10", seed_y=None):
    """`seed_x`: an x value (in axis units) near the left end of the curve where nothing else of
    its colour lies; `seed_y`: the y value there (optional: else the topmost run)."""
    from boxgraph import digitize as D

    B = _box()
    axis = B.panels(im)[0]
    cal = B.calibrate(im, axis, im.shape[1], y_labels, y_scale)
    xc = x_calibration(im, cal, axis, x_labels, x_scale)

    def col_of(x):
        u = math.log10(x) if x_scale == "log10" else x
        return (u - xc["a"]) / xc["b"]

    m = B.colour_mask(im, colour)
    m[int(cal["x_row"]) - 2:, :] = False
    m[:, :axis[1] + 3] = False
    sc = col_of(seed_x)
    runs = B._groups(np.nonzero(m[:, int(sc)])[0].tolist(), gap=2)
    if not runs:
        raise ValueError("no curve pixels at the seed")
    if seed_y is None:
        sr = (runs[0][0] + runs[0][-1]) / 2
    else:
        target = (seed_y - cal["a"]) / cal["b"] if y_scale == "linear" else (math.log10(seed_y) - cal["a"]) / cal["b"]
        sr = min(((g[0] + g[-1]) / 2 for g in runs), key=lambda r: abs(r - target))
    path = D.trace(m, (sc, sr), max_gap=12)
    out = []
    for x in at:
        c = col_of(x)
        ci = int(math.floor(c))
        got = [path[k] for k in (ci, ci + 1, ci - 1, ci + 2, ci - 2) if k in path]
        if not got:
            out.append({"x": x, "y": None, "note": "the traced curve does not reach this x"})
            continue
        centre, half, amb = got[0]
        h = half + 1.0 + cal["misfit"]
        y = B.to_value(cal, centre)
        lo, hi = sorted((B.to_value(cal, centre - h), B.to_value(cal, centre + h)))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [c, centre],
                    "px_lo": centre - half, "px_hi": centre + half,
                    "note": f"band centre at row {centre:.0f}, half-thickness {half:.0f} px"
                            f"{' (merged with another series: interval covers both)' if amb else ''}; "
                            f"y ticks {cal['ticks']} (misfit {cal['misfit']:.1f} px), x ticks {xc['n']} "
                            f"(misfit {xc['misfit']:.1f} px)"})
    return out
