"""Fig. 6, record I: the circles (experimental estimates of g_Na of axon 17), on the record's own zero line. See _fig6pts.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6pts", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6pts.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)


def read(image, at):
    return P.points(image, "I")
