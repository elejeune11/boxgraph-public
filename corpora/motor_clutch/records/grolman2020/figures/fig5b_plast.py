"""Fig. 5B (PDF p. 6): the plasticity (x) of the measured points 0, 2 and 3 from the left
(covalent, dynamic, non-binding by the caption's order; point 1, dynamic-bis, is not in Fig. 2F),
with their horizontal error bars, indexed by position."""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("grolman2020_fig5b", Path(__file__).with_name("_fig5b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().read_plasticity(image, keep=(0, 2, 3))
