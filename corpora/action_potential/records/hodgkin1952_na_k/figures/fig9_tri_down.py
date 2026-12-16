"""Fig. 9 (p. 16): inverted triangles, axon 21 (second entry).

Axes calibrated in _fig9_10.py from the tick marks (10 mV grid matched to the right-most label,
0 mV; logarithmic decades matched to the labels 1.0, 0.1, 0.01, 0.001 with their minor ticks).
The legend box (700, 620, 1650, 1160) (crop pixels) is left out: its sample markers are not data.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig9_10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig9_10.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.markers(image, 'triangle_down', 0, (700, 620, 1650, 1160))
