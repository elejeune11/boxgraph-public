"""Fig. 11 (p. 18): crosses (the two lowest circles re-plotted on 100 times the scale), read on the right-hand scale (0.1 per labelled step).

Axes calibrated in _fig11_12.py from the tick marks (10 mV grid with 0 mV at the right spine;
each ordinate's ticks on a grid with 0 at the abscissa and the labelled step 10 left, 0.1 right).
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig11_12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig11_12.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.markers(image, 'cross', 'right', 10, 0.1)
