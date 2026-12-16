"""Fig. 13a (p. 21): crosses (peak INa in sea water, measured)

Axes calibrated in _fig13.py from the tick marks (10 mV and 0.1 mA/cm2 grids, matched to the printed
labels); markers are found from the image (pixels from which four diagonal arms are dark), and the one nearest each requested V is read; see markers_at.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.markers_at(image, at, 'cross')
