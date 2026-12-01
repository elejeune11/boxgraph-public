"""Fig. 6E, the blue filled squares (Collagen gel, experiment).
Axis calibration: x from its tick marks, valued [100, 1000, 10000] (log10; the major ticks, the longest); y from its tick marks, valued [0.0, 0.2, 0.4, 0.6, 0.8, 1.0].
At each x asked for, the marker of this colour nearest it is read. Markers above y = 0.95 are the legend's. See _kit.py (marker_series) for the method."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)

COLOUR = (0, 32, 192)


def read(image, at):
    return K.marker_series(image, COLOUR, 70, [100, 1000, 10000], [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], at=at, xlog=True, ymax=0.95,
                           snap=1.2, interp=False, xmajor=0.75)
