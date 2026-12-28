"""Fig. 1 A (p. 2): the superimposed current records during the pulses to +20 mV in 50 mM K+
Calibration and tracing are in _fig1.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.record(image, "A_step", at)
