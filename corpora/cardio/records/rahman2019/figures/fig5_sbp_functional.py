"""Fig. 5 (PDF p. 8), systolic BP, mmHg panel: functional MVD (orange triangles). See _fig5.py for the method.
The y labels below are the printed tick labels, lowest first."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rahman_fig5", Path(__file__).with_name("_fig5.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [100, 120, 140, 160, 180, 200, 220]


def read(image, at):
    return F.read_series(image, Y_LABELS, "orange", at)
