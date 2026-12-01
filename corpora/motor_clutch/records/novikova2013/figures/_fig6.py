"""Fig. 6 reading code: <tau>(s) on a log axis against Phi, Nt = 1024, gamma = 0.1.

Axes from the image: x major ticks labelled 200, 400, ..., 1400; y major ticks labelled
10^4, 10^8, 10^12, 10^16, 10^20 (the lowest major tick, at the x axis, is unlabelled and
skipped). Solid line (pathway model, Eq. 12): the long black components; dashed line
(Arrhenius law, Eq. 11): the dashes left when the solid line (widened) is removed.
"""
import importlib.util
import os

from scipy import ndimage

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

SOLID_AREA = 3000


def setup(image):
    d = A.dark(image)
    ax = A.axis_lines(d)
    xax, _ = A.calibrate(d, ax, "x", 200.0, 200.0)
    yax, _ = A.calibrate(d, ax, "y", 4.0, 4.0, scale="log10", skip=1)
    m = d.copy()
    r_axis = ax["xrow"][0] - 25
    c_axis = ax["ycol"][1] + 25
    m[r_axis:, :] = False
    m[:, :c_axis] = False
    return m, ax, xax, yax, r_axis, c_axis


def _trace_from(mask, xax, seeds, c_axis, r_axis, width, which=0):
    path = {}
    for xs in seeds:
        c0 = int(round(xax.pixel(xs)))
        runs = []
        for off in range(0, 60, 2):
            runs = A.column_runs(mask, c0 + off, 0, r_axis)
            if runs:
                c0 = c0 + off
                break
        if not runs:
            continue
        p = A.trace(mask, c0, runs[min(which, len(runs) - 1)][0], c_axis, width - 3, 0, r_axis, max_gap=60)
        for k, v in p.items():
            path.setdefault(k, v)
    return path


def solid(image, at):
    m, ax, xax, yax, r_axis, c_axis = setup(image)
    s = A.keep_large(m, SOLID_AREA)
    path = _trace_from(s, xax, (800.0, 300.0, 1300.0), c_axis, r_axis, image.shape[1])
    lw = A.line_width(s, xax.pixel(600), xax.pixel(900), 0, r_axis)
    return [A.point(xax, yax, x, path, lw, f"line {lw:.0f} px") for x in at]


def dashed(image, at):
    m, ax, xax, yax, r_axis, c_axis = setup(image)
    s = A.keep_large(m, SOLID_AREA)
    dm = m & ~ndimage.binary_dilation(s, iterations=3)
    dm = A.keep_large(dm, 40)
    path = _trace_from(dm, xax, (800.0, 200.0, 500.0, 1350.0), c_axis, r_axis, image.shape[1])
    lw = A.line_width(dm, xax.pixel(600), xax.pixel(900), 0, r_axis)
    return [A.point(xax, yax, x, path, lw, f"dashed line {lw:.0f} px") for x in at]
