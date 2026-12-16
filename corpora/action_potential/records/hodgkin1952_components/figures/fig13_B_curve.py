"""Fig. 13 B: the potassium conductance curve, before, during and after the 25 mV pulse.
Seeds are rough pixel positions on each of the three pieces."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

SEEDS = {"pre": (1000, 3903), "pulse": (2271, 2763), "post": (4183, 3737)}


def read(image, at):
    return F.read_segments(image, at, "B", SEEDS, "curve B")
