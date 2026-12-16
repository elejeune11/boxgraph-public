"""Fig. 3b (PDF p. 6): the trace labelled 25 (middle of three). See _fig3b.py and _lib.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig3b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3b.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_trace(image, at, 1)
