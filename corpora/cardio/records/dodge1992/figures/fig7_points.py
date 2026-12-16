"""Fig. 7 (p. 9): every marker of the four dominance groups (49 patients by the caption), as one
set of points. See _fig7.py for the method and intervals."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_markers(image, at)
