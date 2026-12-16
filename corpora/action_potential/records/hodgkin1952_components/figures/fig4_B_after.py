"""Fig. 4 B after the pulse: ionic current in choline sea water after the pulse"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, 1, "R", (2809, 2633), (4530, 2621), "B after the pulse")
