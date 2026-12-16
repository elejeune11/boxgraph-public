"""Fig. 1 A*: the corrected ionic current with maintained depolarization (dashed), after it
separates from B*."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_dashed(image, at, "S", (158, 5936), (2400, 5807), "A* (dashed)")
