"""Fig. 11d (p. 28): bar tops (means) and s.e.m. error bars of the platelet aggregation count at
0 and 5 dyne/cm2 (x = 1, 2, bars from the left). The y axis carries unlabelled ticks between the
labelled 0, 50 and 100; they are matched only for the count. See _bars.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_bars", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bars.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

LABELS = [0, None, 50, None, 100]


def read(image, at):
    return B.read_bars(image, at, LABELS, scale=1.0, frac=0.1, min_cap=70)
