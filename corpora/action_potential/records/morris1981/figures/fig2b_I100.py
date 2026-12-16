"""Fig. 2b (PDF p. 5): the trace labelled 100 (middle of three). See _fig2b.py and _lib.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig2b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2b.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_trace(image, at, 1)
