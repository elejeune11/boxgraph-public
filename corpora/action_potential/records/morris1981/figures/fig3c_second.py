"""Fig. 3c (PDF p. 6): the lower trace, the second of the two stimuli. See _fig3c.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig3c", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3c.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_trace(image, at, 1)
