"""Fig. 6, right panel (p. 8), Dilated Cardiomyopathy: the 12 square markers. See _fig6.py for the method and intervals."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_markers(image, at)
