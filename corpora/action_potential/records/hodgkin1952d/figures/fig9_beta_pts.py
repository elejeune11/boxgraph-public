"""Fig. 9: beta_h, every marker left of V = -30.5 mV (method A, axons 17, 20, 21) and the solid
markers right of it (method B, axons 37, 38, 39, 39*). See _fig9.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig9", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig9.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.points(image, "beta")
