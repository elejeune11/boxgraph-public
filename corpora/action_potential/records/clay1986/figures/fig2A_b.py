"""Fig. 2 A (p. 2): record b: tail current at -100 mV after the 20-ms pulse to +20 mV in 50 mM K+, relative to its height at 0.5 ms
Calibration and tracing are in _fig2.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.record(image, "50b", at)
