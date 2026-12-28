"""Fig. 21 B: the curve labelled 11.8. See _fig21.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig21", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig21.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, "p118")
