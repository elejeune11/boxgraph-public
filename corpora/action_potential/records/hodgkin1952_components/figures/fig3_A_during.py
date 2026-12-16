"""Fig. 3 A during the pulse (sea water, depolarized to about the sodium potential)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, "A", (229, 1145), (1246, 1190), "record A during the pulse")
