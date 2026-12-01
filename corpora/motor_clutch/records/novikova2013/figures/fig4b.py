"""Fig. 4(b): the barrier height Delta U against Phi (gamma = 0.1), the only curve in the panel.

Axes from the image: x major ticks labelled 50, 100, 150; y major ticks labelled 10, 20,
30, 40. The curve is the black ink in the plot, traced from the column at Phi = 100.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def read(image, at):
    d = A.dark(image)
    ax = A.axis_lines(d)
    xax, _ = A.calibrate(d, ax, "x", 50.0, 50.0)
    yax, _ = A.calibrate(d, ax, "y", 10.0, 10.0)
    m = d.copy()
    r_axis = ax["xrow"][0] - 40
    c_axis = ax["ycol"][1] + 25
    m[r_axis:, :] = False
    m[:, :c_axis] = False
    c0 = int(round(xax.pixel(100.0)))
    r0 = A.column_runs(m, c0, 0, r_axis)[0][0]
    path = A.trace(m, c0, r0, c_axis, image.shape[1] - 3, 0, r_axis)
    lw = A.line_width(m, c0 - 200, c0 + 200, 0, r_axis)
    return [A.point(xax, yax, x, path, lw, f"line {lw:.0f} px") for x in at]
