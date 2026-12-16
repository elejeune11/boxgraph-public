"""Fig. 4 gamma: sodium current estimated as (alpha - beta) x 0.92"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, 2, "L", (242, 4319), (1510, 3624), "gamma")
