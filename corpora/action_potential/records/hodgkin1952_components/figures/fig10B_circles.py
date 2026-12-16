"""Fig. 10 B: the circles (peak tail currents of Fig. 10 A divided by 112 mV)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_circles(image, "B", (2900, 50, 3150, 260))  # around the letter B
