"""Fig. 2b, upper panel: unfolding force histogram of the FL-talin rod at 3.8 pN/s (grey bars).

x: the frame's left and right lines are the printed 0 and 30 pN; ticks matched to 10 and 20.
y: the bottom frame line is the printed 0, the left-frame tick 100, and the top frame line the printed
200 (the label stands at the frame's top edge). See _hist for the bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist  # noqa: E402


def read(image, at):
    cal = _hist.calibrate(image, (0.0, 30.0), [10.0, 20.0], [100.0], ytop=200.0)
    return _hist.read(image, cal, note="counts of unfolding events per force bin")
