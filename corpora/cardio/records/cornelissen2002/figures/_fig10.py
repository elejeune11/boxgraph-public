"""Also used for Fig. 11A (PDF p. 11, velocity against diameter, basal and adenosine panels: open
circles the data of Stepp et al., filled circles the model; no legend in those panels, so the marker
size is the median size of the solid blobs in the plot; x ticks 0, 250, 500 um, y ticks 0-30 mm/s).

Fig. 10 (PDF p. 10): percent diameter change against control diameter. A: adenosine (circles);
B: NO-synthesis inhibition (inverted triangles). Open symbols: the data of Jones et al. (ref 18), redrawn;
filled symbols joined by a line: the model prediction. Each panel is its own crop.

Calibration: x axis = lowest long dark row, outward ticks matched to 0, 200, 400 um (the 400 tick is the
frame corner; matched from the origin if hidden); y axis = leftmost long dark column, outward ticks
matched to the printed labels from the bottom.
Markers: the ink mask is every non-white pixel, with marker-sized enclosed holes filled (white marker
interiors); markers are found by template matching against the panel's symbol (circle or inverted
triangle) sized from the legend symbols (the two symbols with text to their right, at the top of the
plot), which are then left out. A marker is filled when its centre is ink in the dark mask, open
otherwise. Overlapping markers are found where the shape still fits wholly in ink; markers fused with
others give intervals spanning every place the shape fits.
"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("cornelissen2002_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
C.FULL_COV = 0.95

_d = importlib.util.spec_from_file_location("cornelissen2002_dist", Path(__file__).with_name("_dist.py"))
D = importlib.util.module_from_spec(_d)
_d.loader.exec_module(D)

YLAB = {"A": [-20, 0, 20, 40, 60], "B": [-40, -20, 0, 20, 40, 60], "11A": [0, 10, 20, 30]}
SHAPE = {"A": "circle", "B": "down", "11A": "circle"}
XLAB = {"A": (0, 200, 400), "B": (0, 200, 400), "11A": (0, 250, 500)}


def calib(d, xl, yl):
    xrows, ycols = C.axes_lines(d)
    H, W = d.shape
    tx = C.major(C.ticks_x(d, xrows, ycols[0] - 6, W, "out", 4, 14))
    ty = C.major(C.ticks_y(d, ycols, 0, xrows[1] + 6, "out", 4, 14))
    return C.axis_seq(tx, xl, what="x"), C.axis_seq(sorted(ty, reverse=True), yl, what="y"), xrows, ycols


def markers(image, panel):
    d = C.dark(image)
    xa, ya, xrows, ycols = calib(d, list(XLAB[panel]), YLAB[panel])
    H, W = d.shape
    g = C.dark(image, D.GREY)
    # legend symbols: blobs in the top quarter of the plot with text to their right
    top_blobs = C.blobs(g, (ycols[1] + 10, 0, W - 10, int(0.35 * xrows[0])), open_size=13, min_area=600, max_area=20000)
    leg = []
    for b in top_blobs:
        s0 = max(b["w"], b["h"])
        r0, r1 = int(b["row"] - 0.4 * s0), int(b["row"] + 0.4 * s0)
        band = d[r0:r1, int(b["right"] + 0.5 * s0):int(b["right"] + 4 * s0)]
        if band.size and band.mean() > 0.12:
            leg.append(b)
    if leg:
        s = float(np.median([max(b["w"], b["h"]) for b in leg]))
    else:  # no legend in the panel: the median size of the solid blobs in the plot
        pb = C.blobs(g, (ycols[1] + 10, 0, W - 10, xrows[0] - 10), open_size=21, min_area=1500, max_area=20000)
        s = float(np.median([max(b["w"], b["h"]) for b in pb]))
    mask = D.solid_mask(g, s)
    kind = SHAPE[panel]
    fw, fh = D.PROP[kind]
    t = C.ndimage.binary_erosion(C.synth(kind, int(round(fw * s)), int(round(fh * s))), iterations=4)
    box = (ycols[1] + 6, 0, W, xrows[0] + int(0.6 * s))
    found = C.find_markers(mask, t, box, min_score=0.25, grow=4, sep=1.25 * s)
    out = {"open": [], "filled": []}
    # the legend box: right of the legend symbols' line samples, down to below the last symbol
    lc = min(b["col"] for b in leg) - 2.0 * s if leg else W
    lr = max(b["row"] for b in leg) + 0.8 * s if leg else -1
    for m in found:
        if m["col"] > lc and m["row"] < lr:
            continue
        r, c = int(m["row"]), int(m["col"])
        k = max(2, int(0.22 * s))  # wide enough that a line crossing an open marker stays a minority
        centre = d[r - k:r + k + 1, c - k:c + k + 1].mean()
        out["filled" if centre > 0.6 else "open"].append(m)
    for k in out:
        out[k].sort(key=lambda m: m["col"])
    return xa, ya, out


def read_spec(image, at, panel, which):
    xa, ya, found = markers(image, panel)
    return [C.marker_reading(m, xa, ya) for m in found[which]]
