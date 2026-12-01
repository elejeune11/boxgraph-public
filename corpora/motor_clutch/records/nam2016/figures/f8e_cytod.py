"""Fig. 8E: the three bars (blue High CytoD, orange Medium CytoD, red CTL) with their error bars.
Axes calibrated from the image: y ticks matched to 0.2-1.0, the three category ticks to 1-3.
x reported as the CytoD concentration the Methods give each condition (10, 1 and 0 uM).
Method: _f8.read_bars (see _f8.py)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_f8", Path(__file__).with_name("_f8.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_bars(image, [(1, (0, 40, 198), 10.0), (2, (247, 106, 9), 1.0), (3, (247, 9, 13), 0.0)],
                       [1, 2, 3], [0.2, 0.4, 0.6, 0.8, 1.0])
