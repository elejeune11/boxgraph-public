"""Fig. 3c (p. 5): ionic current trace 9 from the top (V = -129 mV), 30 % sodium sea water (after replacing).

Calibration and tracing in _fig3_4.py; current from the 1 mA/cm2 bar of panel a (used for all three panels); zero at the trace's
stub before t = 0, counted upward (inward positive).
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3_4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3_4.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.trace(image, 2, 8, at, [1, None, None], 0)
