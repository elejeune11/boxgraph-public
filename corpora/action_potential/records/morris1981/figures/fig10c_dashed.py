"""Fig. 10c (PDF p. 17): the dashed line, tau_K doubled (lambdabar_N = 1/30). See _fig10.py and _lib.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_dashed(image, at)
