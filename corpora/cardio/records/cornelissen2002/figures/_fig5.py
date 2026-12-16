"""Fig. 5 (PDF p. 6). A: simulated pressure-flow lines (normalized flow against perfusion pressure),
three curves in black: "No tone" (top), "Myo + Flow, A = 0.046" (middle), "Myo" (bottom), with the
reference lines at normalized flow 1.0 and pressure 90 mmHg. B: normalized flow at 90 mmHg against the
attenuation factor A, filled circles joined by a line.

Calibration: x axis = lowest long dark row, outward ticks matched to the printed labels; y axis =
leftmost long dark column, outward ticks matched to the printed labels (the tick in the frame corner may
be hidden; ticks are then matched from the axis origin, only if evenly spaced).
A: each curve followed from two seed points (data units, read off the crop) by the shared tracer; the
x positions read avoid the 90-mmHg reference line. Near the origin the three curves merge; there the
interval spans the merged run.
B: filled circles = ink components surviving an opening with a 13-px square, about round, no hole; read
at their centroid. The point at A = 0 sits on the y axis and the one at A = 1.0 on the right frame;
they are found the same way (the axis lines are thin and are opened away).
"""
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("cornelissen2002_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

SEEDS = {"notone": [(60, 0.61), (120, 1.24)], "flow": [(60, 0.365), (120, 0.95)], "myo": [(60, 0.27), (120, 0.48)]}


def calib(d, xl, yl):
    xrows, ycols = C.axes_lines(d)
    H, W = d.shape
    tx = C.major(C.ticks_x(d, xrows, ycols[0] - 6, W, "out", 4, 14))
    ty = C.major(C.ticks_y(d, ycols, 0, xrows[1] + 6, "out", 4, 14))
    return C.axis_seq(tx, xl, what="x"), C.axis_seq(sorted(ty, reverse=True), yl, what="y"), xrows, ycols


def read_a(image, at, which):
    d = C.dark(image)
    xa, ya, xrows, ycols = calib(d, [0, 30, 60, 90, 120, 150], [0.0, 0.5, 1.0, 1.5])
    m = d.copy()
    m[:, : ycols[1] + 4] = False
    m[xrows[0] - 4:, :] = False
    return C.trace_read(m, xa, ya, at, SEEDS[which])


def read_b(image, at):
    d = C.dark(image)
    xa, ya, xrows, ycols = calib(d, [0.0, 0.5, 1.0], [0.4, 0.7, 1.0])
    H, W = d.shape
    out = []
    for b in C.blobs(d, (0, 0, W, xrows[1] + 40), open_size=13, min_area=800, max_area=20000):
        if b["hole"] > 0.15 or not (0.7 < b["w"] / b["h"] < 1.4) or b["fill"] < 0.6:
            continue
        out.append(C.marker_value(b, xa, ya))
    out.sort(key=lambda r: r["x"])
    return out
