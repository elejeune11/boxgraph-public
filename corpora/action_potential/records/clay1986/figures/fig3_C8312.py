"""Fig. 3 (p. 3): the open triangles (axon C83.12, as scaled for the plot), each at its centre
Calibration and tracing are in _fig3.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.points(image, "triangle", "C83.12")
