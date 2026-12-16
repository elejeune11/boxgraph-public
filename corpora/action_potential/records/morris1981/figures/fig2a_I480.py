"""Fig. 2a (PDF p. 5): the bottom trace (lowest plateau; 480 uA/cm^2). See _fig2a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig2a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2a.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_trace(image, at, 2)
