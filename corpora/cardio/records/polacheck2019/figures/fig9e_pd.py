"""Fig. 9e (p. 27): bar tops (means) and s.e.m. error bars of Pd for static, syringe pump and
rocker (x = 1, 2, 3, bars from the left). See _bars.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_bars", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bars.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

LABELS = [0, 4, 8]   # printed y tick labels, from the bottom
SCALE = 1e-6         # the axis title prints "Pd (cm/s) x 10^6"


def read(image, at):
    return B.read_bars(image, at, LABELS, scale=SCALE, frac=0.1, min_cap=70)
