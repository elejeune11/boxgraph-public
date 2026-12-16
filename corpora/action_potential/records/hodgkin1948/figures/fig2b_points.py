"""Text-fig. 2, the filled dots (curve b, class 2 axon): each marker's centre, found as what is
left of the dark mask after an opening wider than a drawn line (_fig2.py). No error bars are drawn."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
Fig = _m.Fig


def read(image, at):
    F = Fig(image)
    return F.read_markers(F.filled_dots(), "filled dot")
