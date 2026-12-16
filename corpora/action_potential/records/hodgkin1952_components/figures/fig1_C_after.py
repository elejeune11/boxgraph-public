"""Fig. 1 C after the anodal step at 0.85 msec, past its capacity transient (scale bar 0.5 mA/cm2)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, "C", (158, 4252), (1841, 4226), "record C after the step")
