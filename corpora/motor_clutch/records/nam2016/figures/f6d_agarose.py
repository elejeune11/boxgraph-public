"""Fig. 6D, the red filled circles (Agarose gel, experiment), where not hidden.
Axis calibration: x from its tick marks, valued [20, 40, 60, 80, 100]; y from its tick marks, valued [0, 1, 2, 3].
At each x asked for, the marker of this colour nearest it is read. Markers above y = 1.6 are the legend's. See _kit.py (marker_series) for the method."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)

COLOUR = (240, 0, 0)


def read(image, at):
    return K.marker_series(image, COLOUR, 60, [20, 40, 60, 80, 100], [0, 1, 2, 3], at=at, xlog=False, ymax=1.6,
                           snap=3, interp=False, xmajor=0.0)
