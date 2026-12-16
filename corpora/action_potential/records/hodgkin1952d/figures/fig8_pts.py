"""Fig. 8: the open markers, m_oo of axons 17, 20, 21, every one the marker finder separates.
See _fig8.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.points(image, F.SPEC)
