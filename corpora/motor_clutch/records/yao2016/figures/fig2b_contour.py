"""Fig. 2b, lower panel: unfolded contour length histogram of the FL-talin rod at 3.8 pN/s (grey bars).

x: the frame's left and right lines are the printed 0 and 150 nm; ticks matched to 50 and 100.
y: the bottom frame line is the printed 0, the left-frame tick 200, and the top frame line the printed
400 (the label stands at the frame's top edge). See _hist for the bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist  # noqa: E402


def read(image, at):
    cal = _hist.calibrate(image, (0.0, 150.0), [50.0, 100.0], [200.0], ytop=400.0)
    return _hist.read(image, cal, note="counts of unfolding steps per contour length bin")
