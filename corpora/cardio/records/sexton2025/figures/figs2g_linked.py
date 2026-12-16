"""Fig. S2G (p. 39): linked-list memory span (orange line, upper part of the broken axis). See _figs2g.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_figs2g", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_figs2g.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, "linked")
