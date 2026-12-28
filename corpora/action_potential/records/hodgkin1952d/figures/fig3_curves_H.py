"""Fig. 3, record H: the smooth curve of eqn. (11), on the record's own zero. See _fig3.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, "H")
