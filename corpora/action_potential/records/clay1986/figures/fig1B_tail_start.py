"""Fig. 1 B (p. 2): the depth below zero of the first drawn point of each of the four tails in 300 mM K+, against the time from the start of the pulse; inward counted positive
Calibration and tracing are in _fig1.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.tail_starts(image, "B")
