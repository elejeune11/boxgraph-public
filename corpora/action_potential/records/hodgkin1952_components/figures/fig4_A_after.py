"""Fig. 4 A after the pulse: ionic current in sea water after the pulse (tail)"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, 0, "R", (2809, 1435), (4379, 1329), "A after the pulse")
