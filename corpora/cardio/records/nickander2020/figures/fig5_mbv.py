"""Fig. 5 (p. 5), the Myocardial blood volume bar: bars. See _bars.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_bars", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bars.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

LABELS = [0, 1, 2, 3, 4, 5, 6]  # the printed y-axis labels, from the bottom


def read(image, at):
    return B.read_bars(image, at, LABELS, offset=0)
