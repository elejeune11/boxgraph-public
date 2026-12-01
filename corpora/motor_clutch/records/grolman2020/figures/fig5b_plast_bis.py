"""Fig. 5B (PDF p. 6): the plasticity (x) of measured point 1 from the left (dynamic-bis by the
caption's order), with its horizontal error bar, indexed by position.  The same code as
fig5b_plast (_fig5b.py), kept as its own reading because the dynamic-bis gel has no Fig. 2F
curve to set it against."""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("grolman2020_fig5b", Path(__file__).with_name("_fig5b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().read_plasticity(image, keep=(1,))
