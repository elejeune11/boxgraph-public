"""Fig. 6D, the black open squares (Bingham plastic element, model).
Axis calibration: x from its tick marks, valued [20, 40, 60, 80, 100]; y from its tick marks, valued [0, 1, 2, 3].
Every marker of this colour in the plot box is read at its own x. Markers above y = 1.6 are the legend's. See _kit.py (marker_series) for the method."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)

COLOUR = (0, 0, 0)


def read(image, at):
    return K.marker_series(image, COLOUR, 90, [20, 40, 60, 80, 100], [0, 1, 2, 3], at=at, xlog=False, ymax=1.6,
                           snap=None, interp=False, xmajor=0.0)
