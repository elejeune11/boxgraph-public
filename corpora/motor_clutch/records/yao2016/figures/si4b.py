"""Supplementary Fig. 4b (p. 14): simulated unfolding force histogram of FL-talin at 4 pN/s from 250
simulated traces (dark blue bars with a dark grey outline; the figure is a raster image).

x: the frame's left and right lines are the printed 0 and 30 pN; ticks on the top frame matched to
5, 10, 15, 20 and 25. y: the bottom frame line is the printed 0, the left-frame ticks 100-500, and the
top frame line the printed 600 (the label stands at the frame's top edge). The fill is blue, so the
fill mask accepts colour; see _hist for the bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist  # noqa: E402


def read(image, at):
    cal = _hist.calibrate(image, (0.0, 30.0), [5.0, 10.0, 15.0, 20.0, 25.0],
                          [100.0, 200.0, 300.0, 400.0, 500.0], ytop=600.0, dark_thr=90)
    return _hist.read(image, cal, fill_spread=256, edge_frac=0.4,
                      note="simulated counts of unfolding events per force bin")
