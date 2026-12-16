"""Fig. 8 (p. 16): the exemplar cell's firing frequencies (reciprocal first interspike interval),
open circles. See _fig8.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_kind(image, "open")
