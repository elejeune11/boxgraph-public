"""Fig. 9: the dotted line, Wmax = 13 fJ. Code in _fig9b.py, _fig9.py and _axes.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("novikova2013_fig9b", os.path.join(os.path.dirname(__file__), "_fig9b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, "dotted")
