"""Fig. 5 (p. 9): the thick blue line (all excitatory neurons), at GLIF levels 1-5. See _fig5.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_line(image, at, (0, 0, 255), 18)
