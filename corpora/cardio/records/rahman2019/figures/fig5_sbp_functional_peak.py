"""Fig. 5 (PDF p. 8), systolic BP, mmHg panel: functional MVD (orange triangle) at Peak, which the
reading fig5_sbp_functional leaves out (its triangle lies under its own error cap and the blue
square), read from the triangle's visible base. See _fig5_tri.py for the method. The y labels below
are the printed tick labels, lowest first."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rahman_fig5_tri", Path(__file__).with_name("_fig5_tri.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

Y_LABELS = [100, 120, 140, 160, 180, 200, 220]


def read(image, at):
    return T.read_series(image, Y_LABELS, at)
