"""Fig. 4 C after the pulse: sodium current estimated as (A - B) x 0.99"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, 2, "R", (2869, 4297), (4379, 4198), "C after the pulse")
