"""Fig. 13b (p. 21): circles (peak INa in the low-sodium solution, measured)

Axes calibrated in _fig13.py from the tick marks (10 mV and 0.1 mA/cm2 grids, matched to the printed
labels); markers are found from the image (white holes enclosed by small rings), and the one nearest each requested V is read; see markers_at.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.markers_at(image, at, 'circle')
