"""Fig. 1 B during the pulse: membrane current with a 41 mV depolarization cut short at 0.85 msec."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, "B", (158, 2840), (526, 2658), "record B during the pulse")
