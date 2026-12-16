"""Fig. 4A, normal CFR (blue): the solid lower part of each stacked bar (accelerating waves) at Rest (1), Hyperemia (2), Exercise (3). See _fig4.py for the method.
The y labels below are the printed tick labels, lowest first."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rahman_fig4", Path(__file__).with_name("_fig4.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0, 25, 50, 75, 100]


def read(image, at):
    return F.read_bars(image, Y_LABELS, "blue", "solid", [1, 2, 3])
