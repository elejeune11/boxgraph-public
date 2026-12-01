"""Fig. 5B (PDF p. 6): the four black measured points (spreading speed) with their y error bars."""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("grolman2020_fig5b", Path(__file__).with_name("_fig5b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().read_speeds(image)
