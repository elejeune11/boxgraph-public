"""Fig. 12 (PDF p. 13): parameters of the vessel units against the anatomic diameter, seven panels
(Eqs. A1-A7). In each: a solid line (the interpolation used), filled circles (parameters calculated for
the four vessel groups of Liao and Kuo / Kuo et al.) and open circles (the parameters used in the model,
on the line).

Calibration: x axis = lowest long dark row, its outward ticks matched to 0, 100, ..., 500 um; y axis =
leftmost long dark column, its outward ticks matched to the panel's printed labels (SPEC). Misfit carried
into every interval.
Line: traced from seed points (data units, read off the rendered crop) with the shared tracer; the frame
is masked. Where the line runs under a marker the tracer reports the merged run as the interval.
Filled circles: ink components that survive an opening with a 13-px square, have no hole (an open circle
has one) and are about round; read at their centroid with a quarter of the marker size as interval.
"""
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("cornelissen2002_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

X = [0, 100, 200, 300, 400, 500]
SPEC = {
    "a1": {"y": [0.0, 0.5, 1.0, 1.5], "seeds": [(470, 0.47), (300, 0.82), (50, 1.0)]},
    "a2": {"y": [1, 2, 3], "seeds": [(350, 1.69), (215, 1.52), (140, 2.5), (50, 1.27)]},
    "a3": {"y": [80, 85, 90, 95, 100, 105, 110], "seeds": [(350, 86.3), (230, 94.1), (110, 83.6), (90, 88.5)]},
    "a4": {"y": [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07], "seeds": [(145, 0.062), (200, 0.012)]},
    "a5": {"y": [0, 1, 2, 3, 4, 5], "seeds": [(450, 4.28), (130, 3.5), (300, 4.22)]},
    "a6": {"y": [0, 1, 2, 3, 4], "seeds": [(450, 0.62), (300, 1.58)]},
    "a7": {"y": [0.0, 0.001, 0.002, 0.003, 0.004, 0.005], "seeds": [(165, 0.0039), (200, 0.0021)]},
}


def calib(d, ylabels):
    xrows, ycols = C.axes_lines(d)
    H, W = d.shape
    tx = C.major(C.ticks_x(d, xrows, ycols[0] - 6, W, "out", 4, 14))
    ty = C.major(C.ticks_y(d, ycols, 0, xrows[1] + 6, "out", 4, 14))
    xa = C.axis_seq(tx, X, what="x")
    ya = C.axis_seq(sorted(ty, reverse=True), ylabels, what="y")
    return xa, ya, xrows, ycols


def plot_mask(d, xa, ya, xrows, ycols):
    m = d.copy()
    m[:, : ycols[1] + 4] = False
    m[xrows[0] - 4:, :] = False
    top = int(round(ya.to_pixel(SPEC_Y_TOP[0]))) if SPEC_Y_TOP else 0
    m[: top + 6, :] = False
    right = int(round(xa.to_pixel(500)))
    m[:, right - 6:] = False
    return m


SPEC_Y_TOP = []


def read_line(image, at, panel):
    d = C.dark(image)
    sp = SPEC[panel]
    xa, ya, xrows, ycols = calib(d, sp["y"])
    SPEC_Y_TOP[:] = [sp["y"][-1]]
    m = plot_mask(d, xa, ya, xrows, ycols)
    return C.trace_read(m, xa, ya, at, list(sp["seeds"]))


def read_filled(image, at, panel):
    d = C.dark(image)
    sp = SPEC[panel]
    xa, ya, xrows, ycols = calib(d, sp["y"])
    SPEC_Y_TOP[:] = [sp["y"][-1]]
    m = plot_mask(d, xa, ya, xrows, ycols)
    H, W = d.shape
    out = []
    for b in C.blobs(m, (0, 0, W, H), open_size=13, min_area=800, max_area=20000):
        if b["hole"] > 0.15 or not (0.75 < b["w"] / b["h"] < 1.33) or b["fill"] < 0.65:
            continue
        out.append(C.marker_value(b, xa, ya))
    out.sort(key=lambda r: r["x"])
    return out
