"""Fig. 4 alpha: ionic current in sea water, maintained 51 mV depolarization"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, 0, "L", (211, 1459), (1510, 861), "alpha")
