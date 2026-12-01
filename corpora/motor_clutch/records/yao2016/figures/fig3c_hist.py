"""Fig. 3c, lower panel: unfolding force histogram of R8 alone at 3.8 pN/s (grey bars).

x: the frame's left and right lines are the printed 0 and 20 pN; ticks matched to 5, 10 and 15.
y: the bottom frame line is the printed 0, the left-frame ticks 50 and 100 (the top frame is not
labelled). See _hist for the bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist  # noqa: E402


def read(image, at):
    cal = _hist.calibrate(image, (0.0, 20.0), [5.0, 10.0, 15.0], [50.0, 100.0])
    return _hist.read(image, cal, note="counts of R8 unfolding events per force bin")
