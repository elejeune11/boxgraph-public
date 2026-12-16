"""Fig. 2A (PDF p. 3): the smooth (normal) curve drawn over the histogram, read at the requested x.
Calibration in _fig2.py; the bar tops come from fig2a_bars.py.

The curve is traced column by column from the left, starting just right of the y axis at the lowest
ink run clear of the x axis line (the curve rises from the axis there and nothing else is drawn in the
first bin). In each next column the ink run (shorter than 6 line widths, so not a bar side) nearest the
row extrapolated by a straight line through the last 12 traced columns is taken, if within 40 px plus
2 px per column skipped since the last traced one; only clean columns (below) steer the
extrapolation, so the trace is not captured by a bar top it crosses. A traced column is clean when its run is clear of the bin's bar top (by a line width + 4 px) and of a bin edge (same
margin), so the run is the curve's own stroke. At each requested x, the nearest clean column within
15 px gives the value: the centre row of the run; 95% interval: half the run length + 2 px + the
calibration misfit. A position with no clean column nearby (the curve crosses a bar top or a bar side
there) is not read.
"""
import importlib.util
from pathlib import Path

import numpy as np


def _load(name):
    spec = importlib.util.spec_from_file_location(f"meuwissen2001_{name}", Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    L = _load("_fig2")
    B = _load("fig2a_bars")
    xl, yl = [0.25 * i for i in range(21)], [5.0 * i for i in range(9)]
    d = L.ink(image)
    cal = L.calibrate(d, xl, yl)
    lw = cal["lw"]
    ax_top = cal["xr"][0]
    centres = [0.25 + 0.5 * i for i in range(10)]
    bars = B.bar_tops(image, centres, xl, yl)
    edges = [cal["col"](0.5 * i) for i in range(11)]
    c0 = cal["yc"][-1] + lw + 6
    c1 = int(round(cal["col"](5.0)))
    trace = {}
    prev = []
    for c in range(c0, c1):
        cands = [(a, b) for a, b in L.runs(d[: ax_top - 1, c]) if b - a < 6 * lw and b < ax_top - 3]
        if not cands:
            continue
        if not prev:
            a, b = max(cands, key=lambda r: r[1])
        else:
            last = prev[-12:]
            if len(last) >= 2:
                cs_, rs_ = np.array([p[0] for p in last], float), np.array([p[1] for p in last], float)
                k, m = np.polyfit(cs_, rs_, 1)
                pred = k * c + m
            else:
                pred = prev[-1][1]
            a, b = min(cands, key=lambda r: abs(0.5 * (r[0] + r[1]) - pred))
            if abs(0.5 * (a + b) - pred) > 40 + 2 * (c - prev[-1][0]):
                continue
        row = 0.5 * (a + b)
        x = cal["xa"] + cal["xb"] * c
        k = min(max(int(x // 0.5), 0), 9)
        top_row = bars[k]["px"][1]
        clean = abs(row - top_row) > 0.5 * (b - a) + lw + 4 and min(abs(c - e) for e in edges) > lw + 4
        if clean or not prev:
            prev.append((c, row))  # only the curve's own stroke steers the extrapolation
        trace[c] = (row, a, b, clean)
    mis = max(cal["xm"], cal["ym"])
    out = []
    for x in at:
        c = cal["col"](x)
        near = [cc for cc, t in trace.items() if t[3] and abs(cc - c) <= 15]
        if not near:
            out.append({"x": float(x), "y": None, "note": "the curve crosses a bar top or side here, or was not traced"})
            continue
        cc = min(near, key=lambda q: abs(q - c))
        row, a, b, _ = trace[cc]
        p = L.point(cal, x, row, 0.5 * (b - a + 1) + 2 + mis, f"curve run rows {a}-{b} in column {cc}")
        p["px"] = [float(cc), float(row)]
        out.append(p)
    return out
