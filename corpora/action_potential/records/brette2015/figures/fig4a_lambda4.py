"""Fig. 4 A (PDF p. 8): collective Na channel activation against V, the black curve
(lambda = 4, adapted from ref. 40). See _fig4a.py for the method."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("brette_fig4a", Path(__file__).with_name("_fig4a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, "black")
