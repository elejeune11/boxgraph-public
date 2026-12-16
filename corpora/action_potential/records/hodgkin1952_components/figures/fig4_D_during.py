"""Fig. 4 D during the pulse: sodium conductance estimated as C/61 mV"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, 3, "R", (2884, 5723), (3322, 5134), "D during the pulse")
