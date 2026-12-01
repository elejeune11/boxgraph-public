"""Fig. 6C, the red open squares (Norton-Hoff plastic element, model).
Axis calibration: x from its tick marks, valued [20, 40, 60, 80, 100]; y from its tick marks, valued [0, 1, 2, 3].
Every marker of this colour in the plot box is read at its own x. Where the blue line covers the top edge of a red square, its centre is put half a full square height above its visible bottom edge. Markers above y = 2.8 are the legend's. See _kit.py (marker_series) for the method."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)

COLOUR = (240, 0, 0)


def read(image, at):
    return K.marker_series(image, COLOUR, 70, [20, 40, 60, 80, 100], [0, 1, 2, 3], at=at, xlog=False, ymax=2.8,
                           snap=None, interp=False, xmajor=0.0,
                           others=[(0, 32, 192)])   # the blue line and squares cross some of these squares
