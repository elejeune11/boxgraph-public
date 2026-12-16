"""Fig. 5 (PDF p. 8), heart rate, bpm panel: functional MVD (orange triangles), read from each
triangle's visible base. See _fig5_tri.py for the method. The y labels below are the printed tick
labels, lowest first. Triangles covered by the other two series are returned with no value."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rahman_fig5_tri", Path(__file__).with_name("_fig5_tri.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

Y_LABELS = [60, 80, 100, 120, 140]


def read(image, at):
    return T.read_series(image, Y_LABELS, at)
