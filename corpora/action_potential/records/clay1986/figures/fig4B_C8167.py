"""Fig. 4 B (p. 3): the open triangles (axon C81.67, tau_tail in 50 over 500 mM K+), each at the centre of its bounding box
Calibration and tracing are in _fig4b.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4b.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.points(image, _f.OPEN, "C81.67")
