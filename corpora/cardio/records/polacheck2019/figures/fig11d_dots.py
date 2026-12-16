"""Fig. 11d (p. 28): the individual dots plotted over the bars (x = 1 for 0 dyne/cm2, 2 for
5 dyne/cm2). The dots at 5 dyne/cm2 sit on the thick zero-height bar; the opening square (31 px,
wider than that bar's outline, narrower than a dot) separates them. See _bars.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_bars", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bars.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

LABELS = [0, None, 50, None, 100]


def read(image, at):
    return B.read_dots(image, LABELS, scale=1.0, open_px=31)
