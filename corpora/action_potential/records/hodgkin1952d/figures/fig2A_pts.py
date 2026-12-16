"""Fig. 2 A: the circles (measured rise of g_K), on A's time bar. See _fig2.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.points(image, F.SPEC_A, 5.2)
