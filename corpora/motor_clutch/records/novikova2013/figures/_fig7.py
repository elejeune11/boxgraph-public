"""Fig. 7 reading code: the computed lifetimes <tau_t> (s) against Phi for four force distributions,
drawn as markers joined by lines: black discs (line with points), blue squares, magenta diamonds,
green triangles.

Axes from the image: the x axis is the longest horizontal dark line, the y axis the longest
vertical one. x: the y axis line is Phi = 0 (labelled "0" under it) and the two long x ticks are
1000 and 1500 (the 500 tick is hidden by markers). y: the x axis line is <tau_t> = 0, and the two
y ticks are 1 x 10^5 and 2 x 10^5 (labelled "10^5" and "2.10^5").

Markers: the series' colour mask (black: dark ink inside the plot), opened with a disk wider
than the joining line (the lines vanish, the markers stay); components whose area is within
0.88-1.15 of the series' median marker area are whole, unoverlapped markers (a marker
partly hidden behind another loses more than 12% of its area, and its centroid would shift). Markers merged with
another marker or partly hidden fall outside that range and are left out. The value is at the
marker's centre: the centroid for discs, squares and diamonds; for triangles the middle of the
bounding box, with the distance to the centroid added to the interval (where the plotting
program anchors a triangle is not visible).
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

RGB = {"green": (0, 175, 0), "magenta": (170, 20, 150), "blue": (10, 50, 255)}


def setup(image):
    d = A.dark(image)
    ax = A.axis_lines(d)
    tx = sorted(A.ticks(d, ax, "x"), key=lambda t: -t[1])[:2]          # the two long ticks
    ty = sorted(A.ticks(d, ax, "y"), key=lambda t: t[0])                # top first
    ycol = (ax["ycol"][0] + ax["ycol"][1]) / 2.0 + 0.5
    xrow = (ax["xrow"][0] + ax["xrow"][1]) / 2.0 + 0.5
    xax = A.Axis([(ycol, 0.0)] + list(zip(sorted(p for p, _ in tx), [1000.0, 1500.0])))
    yax = A.Axis([(xrow, 0.0)] + list(zip(sorted((p for p, _ in ty), reverse=True), [1e5, 2e5])))
    return d, ax, xax, yax


def read_series(image, which):
    d, ax, xax, yax = setup(image)
    if which == "black":
        m = d.copy()
        m[ax["xrow"][0] - 3:, :] = False
        m[:, :ax["ycol"][1] + 6] = False
        size = 30
    else:
        m = A.colour(image, RGB[which], 80)
        size = 30
    mk = A.blobs(m, size)
    comps = A.components(mk, 50)
    if not comps:
        return []
    med = float(np.median([o["area"] for o in comps]))
    out = []
    for o in comps:
        if not (0.88 * med <= o["area"] <= 1.15 * med):
            continue
        r_cen = o["rows"].mean() + 0.5
        c = o["cols"].mean() + 0.5
        extra = 0.0
        if which == "green":
            r = (o["rows"].min() + o["rows"].max() + 1) / 2.0
            extra = abs(r - r_cen)
        else:
            r = r_cen
        err = 1.0 + max(yax.misfit, 0.5) + extra
        out.append({"x": float(xax.value(c)), "y": float(yax.value(r)),
                    "lo": float(yax.value(r + err)), "hi": float(yax.value(r - err)),
                    "px": [float(c), float(r)], "px_lo": r - err, "px_hi": r + err,
                    "note": (f"{which} marker of {o['area']} px (median {med:.0f}); x {xax.n} marks misfit "
                             f"{xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px"
                             + (f"; triangle anchor uncertainty {extra:.1f} px" if extra else ""))})
    return sorted(out, key=lambda p: p["x"])
