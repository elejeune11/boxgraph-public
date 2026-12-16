"""Fig. 8 zeta: sodium conductance after the step to V2 = -57 mV"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, "R", (3162, 5192), (4692, 4641), "zeta")
