"""Fig. 9e (p. 27): the drawn s.e.m. of each bar (upper error-bar cap minus bar top), x = 1 static,
2 syringe pump, 3 rocker. See _bars.py (read_sem)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_bars", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bars.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

LABELS = [0, 4, 8]
SCALE = 1e-6


def read(image, at):
    return B.read_sem(image, at, LABELS, scale=SCALE, frac=0.1, min_cap=70)
