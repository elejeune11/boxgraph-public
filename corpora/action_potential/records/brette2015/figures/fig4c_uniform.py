"""Fig. 4 C (PDF p. 8): phase slope against distance from soma, the filled circles (Uniform Axon),
adapted from ref. 39. See _fig4c.py for the method."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("brette_fig4c", Path(__file__).with_name("_fig4c.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_series(image, at, "filled")
