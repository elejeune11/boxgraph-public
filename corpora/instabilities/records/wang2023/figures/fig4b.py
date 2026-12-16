"""Fig. 4(b) (PDF p. 7): compressive force p against t; red line 'Theory', dark blue line 'Num'.

Calibration: x ticks found at 125, 250, 375 (0 and 500 are on the frame); y ticks at 0.5, 1.0,
1.5 (x 10^-5). The legend (upper right) is blanked. The red line is drawn over the blue one
where they coincide (rising branch), so the blue line is read only where it is visible."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

LEGEND = [(0.6, 0.0, 1.0, 0.22)]


def read_colour(image, at, kind):
    cal = C.Cal(image, [125, 250, 375], [0.5e-5, 1.0e-5, 1.5e-5])
    return C.curve(image, cal, at, C.color(image, kind), exclude=LEGEND, min_run=4)
