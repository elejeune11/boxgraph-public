"""Fig. 11b (p. 28): bars 1 (ECs, grey) and 2 (ECs with hBMSCs, black), 70-kDa dextran, with
s.e.m. error bars; x is the bar number from the left. See _bars.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_bars", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bars.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

LABELS = [0, 3, 6, 9, 12, 15, 18]
SCALE = 1e-6   # "Pd (cm/s) x 10^6"


def read(image, at):
    return B.read_bars(image, at, LABELS, scale=SCALE, frac=0.1, min_cap=12)
