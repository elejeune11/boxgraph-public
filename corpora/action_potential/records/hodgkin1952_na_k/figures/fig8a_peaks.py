"""Fig. 8a (p. 14): the peak of each sodium conductance trace above its own zero line.

Calibration and tracing in _fig8.py; the conductance scale is panel b's bar.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.peaks_a(image, at)
