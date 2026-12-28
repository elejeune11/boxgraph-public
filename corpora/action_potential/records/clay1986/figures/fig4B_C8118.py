"""Fig. 4 B (p. 3): the filled triangles (axon C81.18, tau_tail in 100 over 300 mM K+), each at the centre of its bounding box
Calibration and tracing are in _fig4b.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4b.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.points(image, _f.FILLED, "C81.18")
