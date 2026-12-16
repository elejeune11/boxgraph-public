"""Fig. 5 (PDF p. 8), MR, mmHg.s-1.cm-1 (microvascular resistance) panel: functional MVD (orange triangles). See _fig5.py for the method.
The y labels below are the printed tick labels, lowest first."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rahman_fig5", Path(__file__).with_name("_fig5.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0, 2, 4, 6, 8, 10]


def read(image, at):
    return F.read_series(image, Y_LABELS, "orange", at)
