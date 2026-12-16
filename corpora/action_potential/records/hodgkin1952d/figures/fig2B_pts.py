"""Fig. 2 B: the circles (measured fall of g_K), on B's time bar. See _fig2.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.points(image, F.SPEC_B, 5.5)
