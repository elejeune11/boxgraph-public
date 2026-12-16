"""Fig. 3B (PDF p. 4): pressure-Tone_myo data of Liao and Kuo for the four vessel groups (filled
circles 255 um, squares 165 um, triangles 100 um, inverted triangles 65 um).

Calibration: x axis = lowest long dark row with its outward ticks matched to 0, 40, 80, 120, 160 mmHg;
y axis = leftmost long dark column with its outward ticks matched to 0.0 ... 1.0 by 0.2.
Markers: template matching (_common.py) with the four legend symbols cut from the panel itself
(the legend lies right of the plot frame) as templates, searched inside the plot frame. Where markers of
two groups overlap, each place is given to the better-matching symbol, and the interval spans every
row where the symbol still fits wholly inside ink.
"""
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("cornelissen2002_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

ORDER = ["circle", "square", "up", "down"]  # legend order, top to bottom


def panel(image):
    d = C.dark(image)
    xrows, ycols = C.axes_lines(d)
    H, W = d.shape
    tx = C.major(C.ticks_x(d, xrows, ycols[0] - 6, W, "out"))
    ty = C.major(C.ticks_y(d, ycols, 0, xrows[1] + 6, "out"))
    xa = C.axis(tx, [0, 40, 80, 120, 160], what="x")
    ya = C.axis(sorted(ty, reverse=True), [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], what="y")
    right = int(round(xa.to_pixel(160)))
    # legend symbols: the ink components in the column band just right of the frame
    legend = C.blobs(d, (right + 40, 0, right + 300, xrows[0]), open_size=13, min_area=1500)
    legend.sort(key=lambda b: b["row"])
    temps = {}
    for name, b in zip(ORDER, legend):
        t = C.template_from(d, (b["left"] - 6, b["top"] - 6, b["right"] + 6, b["bottom"] + 6))
        temps[name] = C.ndimage.binary_erosion(t, iterations=4)  # one source pixel less all round
    box = (ycols[1] + 3, 0, right - 3, xrows[0] - 2)
    # the pressure steps: columns where any symbol is found
    found = {n: C.find_markers(d, t, box, min_score=0.4) for n, t in temps.items()}
    cols = C.column_positions(found)
    return xa, ya, {n: C.find_in_columns(d, t, box, cols, grow=4) for n, t in temps.items()}, cols


def read_spec(image, at, which):
    xa, ya, found, cols = panel(image)
    out = []
    for X, m in zip(cols, found[which]):
        if m is None:
            out.append({"x": xa.to_value(X), "y": None, "px": [X, 0.0],
                        "note": "the symbol fits nowhere in ink at this pressure step: hidden or absent"})
        else:
            out.append(C.marker_reading(m, xa, ya))
    return out
