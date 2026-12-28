"""Fig. 4 A (p. 3): record a at -100 mV: tail current in 300 mM K+, relative to its height 0.5 ms from the left end of the records
Calibration and tracing are in _fig4a.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4a.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.record(image, "m100a", at)
