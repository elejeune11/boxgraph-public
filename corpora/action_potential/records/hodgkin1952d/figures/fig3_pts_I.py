"""Fig. 3, record I: the circles (measured rise of g_K of axon 17), on the record's own zero. See _fig3pts.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3pts", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3pts.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)


def read(image, at):
    return P.points(image, "I")
