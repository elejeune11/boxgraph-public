"""Fig. 9 reading code: N/Nt against E_ECM (kPa) for Wmax = 13 fJ (dotted), 7 fJ (dashed),
1 fJ (solid).

Axes from the image: the x axis carries two long ticks, labelled 50 and 100, and the label
"0.01" at the y axis; the y axis carries three long ticks, labelled 0.1, 0.4 and 0.8 from
the bottom (unevenly spaced labels on an evenly scaled axis: the fit checks this). The three
curves are told apart by the size of their black components: the solid line is long, the
dashes are a few hundred px, the dots smaller.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

SOLID_AREA = 5000
DASH_AREA = (300, 5000)
DOT_AREA = (20, 300)


def setup(image):
    d = A.dark(image)
    ax = A.axis_lines(d)
    tx = A.ticks(d, ax, "x")
    ty = A.ticks(d, ax, "y")
    Lx = max(L for _, L in tx)
    Ly = max(L for _, L in ty)
    xt = sorted(p for p, L in tx if L >= 0.6 * Lx)
    # from the top: 0.8, 0.4, 0.1 (the 0.1 tick is often lost where the curves leave the axis)
    yt = sorted(p for p, L in ty if L >= 0.6 * Ly)
    yaxis_col = (ax["ycol"][0] + ax["ycol"][1]) / 2.0 + 0.5
    xax = A.Axis([(yaxis_col, 0.01)] + list(zip(xt, [50.0, 100.0])))
    yax = A.Axis(list(zip(yt, [0.8, 0.4, 0.1])))
    m = d.copy()
    r_axis = ax["xrow"][0] - 25
    c_axis = ax["ycol"][1] + 12
    m[r_axis:, :] = False
    m[:, :c_axis] = False
    return m, ax, xax, yax, r_axis, c_axis


def _by_area(m, lo, hi):
    out = np.zeros_like(m)
    for o in A.components(m):
        if lo <= o["area"] < hi:
            out[o["rows"], o["cols"]] = True
    return out


def read_curve(image, at, which):
    m, ax, xax, yax, r_axis, c_axis = setup(image)
    if which == "solid":
        cm = A.keep_large(m, SOLID_AREA)
        seeds, gap = (80.0,), 12
    elif which == "dashed":
        cm = _by_area(m, *DASH_AREA)
        seeds, gap = (50.0, 20.0), 70
    else:
        cm = _by_area(m, *DOT_AREA)
        seeds, gap = (20.0, 10.0), 70
    path = {}
    for xs in seeds:
        c0 = int(round(xax.pixel(xs)))
        runs = []
        for off in range(0, 80, 2):
            for cc in (c0 + off, c0 - off):
                runs = [r for r in A.column_runs(cm, cc, 0, r_axis) if r[0] < yax.pixel(0.15)]
                if runs:
                    break
            if runs:
                c0 = cc
                break
        if not runs:
            continue
        p = A.trace(cm, c0, runs[0][0], c_axis, image.shape[1] - 3, 0, r_axis, max_gap=gap)
        for k, v in p.items():
            path.setdefault(k, v)
    lw = A.line_width(cm, c_axis + 50, image.shape[1] - 50, 0, r_axis)
    return [A.point(xax, yax, x, path, lw, f"{which} line {lw:.0f} px") for x in at]
