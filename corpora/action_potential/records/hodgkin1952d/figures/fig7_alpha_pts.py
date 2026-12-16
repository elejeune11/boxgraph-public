"""Fig. 7: the open markers, alpha_m of axons 17, 20, 21 at 6 degC. See _fig7.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.points(image, "alpha")
