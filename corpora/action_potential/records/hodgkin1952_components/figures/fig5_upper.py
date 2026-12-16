"""Fig. 5: the circles of the upper curve after the split (repolarized at 0.32 msec)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_branch(image, "upper")
