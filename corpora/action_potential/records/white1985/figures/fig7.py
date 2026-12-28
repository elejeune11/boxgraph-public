"""Fig. 7 (p. 9): the measured gating current after the prepulse."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traces", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traces.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.fig7(image, at)
