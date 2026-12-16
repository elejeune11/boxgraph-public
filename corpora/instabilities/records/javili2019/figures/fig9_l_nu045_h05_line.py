"""Fig. 9 (p. 16), Fig. 9, Poisson's ratio = 0.45, thickness = 0.50, l_cr panel: the grey analytical line. See _f9.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f9", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f9.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, "linear", 2.0, 2.0)
