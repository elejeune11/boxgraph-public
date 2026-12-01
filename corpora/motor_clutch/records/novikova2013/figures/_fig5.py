"""Fig. 5 reading code: <tau>(s) against Phi, Nt = 128, gamma = 0.1.

Axes from the image: x major ticks labelled 50, 100, 150; y major ticks labelled 50, 100,
..., 300. Solid black line (pathway model, Eq. 12): the one large black component;
dashed black line (Arrhenius law, Eq. 11): the black dashes left when the solid line (widened)
is removed; magenta discs: Gillespie simulations.
"""
import importlib.util
import os

from scipy import ndimage

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def setup(image):
    d = A.dark(image)
    ax = A.axis_lines(d)
    xax, _ = A.calibrate(d, ax, "x", 50.0, 50.0)
    yax, _ = A.calibrate(d, ax, "y", 50.0, 50.0)
    m = d.copy()
    r_axis = ax["xrow"][0] - 25
    c_axis = ax["ycol"][1] + 25
    m[r_axis:, :] = False
    m[:, :c_axis] = False
    return m, ax, xax, yax, r_axis, c_axis


SOLID_AREA = 1500   # px: the solid line, cut by the discs into long pieces; a dash is a few hundred px


def solid(image, at):
    m, ax, xax, yax, r_axis, c_axis = setup(image)
    s = A.keep_large(m, SOLID_AREA)
    c0 = int(round(xax.pixel(100.0)))
    r0 = A.column_runs(s, c0, 0, r_axis)[0][0]
    path = A.trace(s, c0, r0, c_axis, image.shape[1] - 3, 0, r_axis, max_gap=60)
    lw = A.line_width(s, c0 - 100, c0 + 100, 0, r_axis)
    return [A.point(xax, yax, x, path, lw, f"line {lw:.0f} px") for x in at]


def dashed(image, at):
    m, ax, xax, yax, r_axis, c_axis = setup(image)
    s = A.keep_large(m, SOLID_AREA)
    dm = m & ~ndimage.binary_dilation(s, iterations=3)
    dm = A.keep_large(dm, 40)                 # dashes, not anti-aliased specks
    # the dashes are traced from several seeds (a dash near Phi = 20, 90, 110, 160) and the
    # traces merged: discs and the solid line interrupt the dashed line in places
    path = {}
    for xs in (90.0, 20.0, 110.0, 160.0):
        c0 = int(round(xax.pixel(xs)))
        runs = []
        for off in range(0, 60, 2):           # a column through a dash
            runs = A.column_runs(dm, c0 + off, 0, r_axis)
            if runs:
                c0 = c0 + off
                break
        if not runs:
            continue
        p = A.trace(dm, c0, runs[0][0], c_axis, image.shape[1] - 3, 0, r_axis, max_gap=60)
        for k, v in p.items():
            path.setdefault(k, v)
    c0 = int(round(xax.pixel(90.0)))
    lw = A.line_width(dm, c0 - 150, c0 + 150, 0, r_axis)
    return [A.point(xax, yax, x, path, lw, f"dashed line {lw:.0f} px") for x in at]


def points(image):
    m, ax, xax, yax, r_axis, c_axis = setup(image)
    disc = A.blobs(A.magenta(image), 30)
    pts = A.marker_points(xax, yax, disc, 200)
    for p in pts:
        p.pop("_rows", None)
    return pts
