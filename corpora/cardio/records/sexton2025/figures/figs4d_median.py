"""Fig. S4D (p. 42): median patch size per patch-size lower limit (orange lines). See _figs4cd.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_figs4cd", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_figs4cd.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, "D")
