"""Fig. 13 A: the ionic current trace (outward current up, labelled negative), before, during
and after the 25 mV pulse. Seeds are rough pixel positions on each of the three pieces."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

SEEDS = {"pre": (1000, 2286), "pulse": (2271, 1194), "post": (3944, 2104)}


def read(image, at):
    return F.read_segments(image, at, "A", SEEDS, "curve A")
