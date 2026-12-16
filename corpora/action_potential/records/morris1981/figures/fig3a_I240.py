"""Fig. 3a (PDF p. 6): the upper trace (240 uA/cm^2 by the caption). See _fig3a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig3a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3a.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_trace(image, at, True)
