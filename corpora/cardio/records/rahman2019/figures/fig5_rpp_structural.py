"""Fig. 5 (PDF p. 8), RPP, bpm.mmHg (rate-pressure product) panel: structural MVD (red circles). See _fig5.py for the method.
The y labels below are the printed tick labels, lowest first."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rahman_fig5", Path(__file__).with_name("_fig5.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0, 5000, 10000, 15000, 20000, 25000]


def read(image, at):
    return F.read_series(image, Y_LABELS, "red", at)
