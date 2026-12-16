"""Fig. 4B, normal CFR (blue): the BEW bar (1, solid) and the BCW bar (2, hatched) at peak exercise. See _fig4.py for the method.
The y labels below are the printed tick labels, lowest first."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rahman_fig4", Path(__file__).with_name("_fig4.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0, 10, 20, 30, 40, 50]


def read(image, at):
    return F.read_bars(image, Y_LABELS, "blue", "bar", [1, 2])
