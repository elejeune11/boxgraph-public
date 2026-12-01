"""Fig. 5B (PDF p. 6): the red KMC simulation band, read at the requested plasticities."""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("grolman2020_fig5b", Path(__file__).with_name("_fig5b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().read_curve(image, at)
