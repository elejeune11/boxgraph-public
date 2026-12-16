"""Fig. 11d (p. 28): the drawn s.e.m. of each bar (upper error-bar cap minus bar top), x = 1 for
0 dyne/cm2, 2 for 5 dyne/cm2 (that bar has no visible error bar). See _bars.py (read_sem)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_bars", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bars.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

LABELS = [0, None, 50, None, 100]


def read(image, at):
    return B.read_sem(image, at, LABELS, scale=1.0, frac=0.1, min_cap=70)
