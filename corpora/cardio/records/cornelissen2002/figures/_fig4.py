"""Fig. 4 (PDF p. 5): relations for flow-dependent dilation.

Panels B (shear stress-TRF_flow) and C (shear stress-log10[NO]) show the data of Liao and Kuo for four
vessel groups, filled symbols named in the legend under panel C: circle 255 um, inverted triangle
165 um, square 100 um, diamond 65 um. Each crop holds its panel and, at its bottom right, that legend:
the panel is the part of the crop above the legend (the rows above the first legend symbol), the
templates are the four legend symbols cut from the crop itself, in legend order.

Calibration: x axis = lowest long dark row of the panel, outward ticks matched to 0, 2, ..., 10;
y axis = leftmost long dark column, outward ticks matched to the printed labels of the panel.
Markers: template matching (_common.py, find_markers); a place claimed by two symbols goes to the
better match. Panel A's solid line (Eq. 6) is traced from a seed (_common.trace_read).
"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("cornelissen2002_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

ORDER = ["circle", "down", "square", "diamond"]  # legend order, top to bottom
# rows of the crop below which the panel ends (panel B's crop runs on through panel C to the legend)
CUT = {"B": 1680, "C": 10 ** 6}
YLAB = {"B": [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], "C": [-10, -9, -8, -7, -6, -5, -4, -3, -2]}


def legend(d):
    H, W = d.shape
    c0 = int(0.6 * W)
    found = C.blobs(d, (c0, int(0.3 * H), int(0.75 * W), H), open_size=13, min_area=1500)
    found = [b for b in found if 0.6 < b["w"] / b["h"] < 1.6]
    found.sort(key=lambda b: b["row"])
    found = found[-4:]
    temps = {}
    for name, b in zip(ORDER, found):
        temps[name] = C.template_from(d, (b["left"] - 6, b["top"] - 6, b["right"] + 6, b["bottom"] + 6))
    return temps, min(b["top"] for b in found)


def scaled(temps, plot_blobs):
    """The legend symbols are drawn larger than the plotted ones: scale them by the ratio of the
    median size of the symbols found in the plot to the median legend size, then shrink by 4 px."""
    ps = np.median([max(b["w"], b["h"]) for b in plot_blobs])
    ls = np.median([max(t.shape) for t in temps.values()])
    s = ps / ls
    out = {}
    for n, t in temps.items():
        z = C.ndimage.zoom(t.astype(float), s, order=1) > 0.5
        out[n] = C.ndimage.binary_erosion(z, iterations=4)
    return out, s


def calib(d, ylabels, xlabels=(0, 2, 4, 6, 8, 10)):
    xrows, ycols = C.axes_lines(d)
    H, W = d.shape
    tx = C.major(C.ticks_x(d, xrows, ycols[0] - 6, W, "out", 4, 14))
    ty = C.major(C.ticks_y(d, ycols, 0, xrows[1] + 6, "out", 4, 14))
    xa = C.axis_seq(tx, xlabels, what="x")
    ya = C.axis_seq(sorted(ty, reverse=True), ylabels, what="y")
    return xa, ya, xrows, ycols


def read_line_a(image, at):
    """Panel A: the solid line (Eq. 6 fitted through the pooled data), traced from a seed between
    the markers; the crop holds panel A only, the y tick at 1.0 lies in the frame corner."""
    d = C.dark(image)
    xa, ya, xrows, ycols = calib(d, [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], [-9, -8, -7, -6, -5, -4, -3, -2, -1])
    mask = d.copy()
    mask[:, : ycols[1] + 3] = False
    mask[xrows[0] - 3:, :] = False
    top = int(round(ya.to_pixel(1.0)))
    mask[: top + 6, :] = False  # the top frame line
    return C.trace_read(mask, xa, ya, at, [(-6.5, 0.97), (-3.35, 0.3), (-2.2, 0.08), (-1.5, 0.03)])


def read_spec(image, at, panel, which):
    d = C.dark(image)
    temps, top = legend(d)
    # the panel: rows above the legend, without the x-axis title (it has no long rows)
    p = d.copy()
    p[min(top - 40, CUT[panel]):, :] = False
    xa, ya, xrows, ycols = calib(p, YLAB[panel])
    right = int(round(xa.to_pixel(10)))
    box = (ycols[0] - 40, 0, right + 40, xrows[1] + 40)
    pb = C.blobs(p, (ycols[1] + 3, 0, right, xrows[0]), open_size=13, min_area=1000, max_area=8000)
    temps, _ = scaled(temps, pb)
    found = {n: C.find_markers(p, t, box, min_score=0.35, grow=4) for n, t in temps.items()}
    found = C.prefer_larger(p, C.resolve(found), temps)
    # a circle and a diamond differ at the diamond's tips, which stand out beyond the circle:
    # a "circle" with ink at three or four of the diamond's tip points is a diamond
    hd, wd = temps["diamond"].shape
    keep = []
    for m in found["circle"]:
        tips = [(m["row"], m["col"] - 0.5 * wd), (m["row"], m["col"] + 0.5 * wd),
                (m["row"] - 0.5 * hd, m["col"]), (m["row"] + 0.5 * hd, m["col"])]
        n_ink = sum(bool(p[int(r) - 2:int(r) + 3, int(c) - 2:int(c) + 3].any()) for r, c in tips)
        if n_ink >= 3:
            found["diamond"].append(m)
        else:
            keep.append(m)
    found["circle"] = keep
    found["diamond"].sort(key=lambda m: m["col"])
    return [C.marker_reading(m, xa, ya) for m in found[which]]
