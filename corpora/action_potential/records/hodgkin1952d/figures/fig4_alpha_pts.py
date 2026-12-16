"""Fig. 4: the open markers, alpha_n of axons 15-21 scaled to 6 degC. See _fig4.py and _hh.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.points(image, "open")
