"""Fig. 12 lower: the trace labelled 92. See _fig12l.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12l", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12l.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # top run (after its peak, before the 20 trace rises past it); second run below the 20 trace
    # to 1.8 msec; the lowest run (its positive phase) from 2.3 to 2.9 msec
    return F.read(image, at, [(0.0, 0.12, 1), (0.5, 0.85, 1), (0.95, 1.8, 2), (2.3, 2.9, -1)])
