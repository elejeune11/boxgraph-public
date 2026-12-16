"""Fig. 4c (p. 5): ionic current trace 4 from the top (V = -112 mV), sea water (after replacing).

Calibration and tracing in _fig3_4.py; current from the panel's own scale bar; zero at the trace's
stub before t = 0, counted upward (inward positive).
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3_4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3_4.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.trace(image, 2, 3, at, [2, 0.4, 2], None)
