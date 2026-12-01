"""Supplementary Fig. 2 (p. 12): unfolding force (a) and unfolding contour length (b) histograms of
five constructs at 3.4-3.8 pN/s, stacked panels with a shared x axis (the figure is a raster image).

Each subpanel is cropped between its own top and bottom frame lines. x: the frame's left and right
lines stand for the axis limits printed under the bottom panel (0 and 30 pN in a; 0 and 150 nm in b),
the inward ticks on the subpanel's top frame for the interior labels (10, 20; 50, 100). y: the bottom
frame line is the printed 0, the inward ticks on the left frame the labels printed beside them
(bottom-up), and in the FL-talin subpanels the top frame line the top label printed at it. See _hist
for the bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist  # noqa: E402

X = {"a": ((0.0, 30.0), [10.0, 20.0]), "b": ((0.0, 150.0), [50.0, 100.0])}
Y = {  # labels printed beside the left-frame ticks, bottom-up
    ("a", "FL"): [100.0], ("a", "R1R3"): [50.0], ("a", "R4R6"): [200.0],
    ("a", "R7R9"): [20.0, 40.0], ("a", "R9R12"): [50.0],
    ("b", "FL"): [200.0], ("b", "R1R3"): [50.0], ("b", "R4R6"): [200.0],
    ("b", "R7R9"): [20.0, 40.0], ("b", "R9R12"): [100.0],
}
# the FL-talin subpanels print their top label (200; 400) at the top frame line, which has no tick
YTOP = {("a", "FL"): 200.0, ("b", "FL"): 400.0}


def read(image, panel, construct):
    xframe, xt = X[panel]
    cal = _hist.calibrate(image, xframe, xt, Y[(panel, construct)], dark_thr=110,
                          ytop=YTOP.get((panel, construct)))
    what = "unfolding force" if panel == "a" else "unfolding contour length"
    # the raster's frame line has a blurred grey band 0.4 line widths deep: a bar lower than that
    # (about 2-4 counts) cannot be told from the frame line
    return _hist.read(image, cal, edge_frac=0.4, note=f"{construct}: counts per {what} bin")
