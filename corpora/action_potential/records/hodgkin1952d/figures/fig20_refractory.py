"""Fig. 20, lower half: the first (earliest) of the five responses to a second shock. See _fig20.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig20", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig20.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, "s1")
