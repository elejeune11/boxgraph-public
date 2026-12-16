"""Fig. 8b (p. 14): potassium conductance trace 6 from the top (V = -113 mV, label in panel a).

Calibration and tracing in _fig8.py; zero at the trace's stub before t = 0.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.trace_b(image, 5, at)
