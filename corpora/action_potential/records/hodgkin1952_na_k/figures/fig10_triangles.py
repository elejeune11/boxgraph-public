"""Fig. 10 (p. 16): triangles, axon 21.

Axes calibrated in _fig9_10.py from the tick marks (10 mV grid matched to the right-most label,
10 mV; logarithmic decades matched to the labels 1.0, 0.1, 0.01, 0.001 with their minor ticks).
The legend box (580, 560, 1300, 1120) (crop pixels) is left out: its sample markers are not data.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig9_10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig9_10.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.markers(image, 'triangle_up', 10, (580, 560, 1300, 1120))
