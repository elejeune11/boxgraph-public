"""Fig. 12 (PDF p. 18): trace 6 from the top, the HH equations for I = -400 uA/cm2. See _fig12.py for the method."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_trace(image, at, 5)
