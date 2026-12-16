"""Fig. 1 A: membrane current with a maintained 41 mV depolarization (inward up)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, "A", (158, 933), (1841, 499), "record A")
