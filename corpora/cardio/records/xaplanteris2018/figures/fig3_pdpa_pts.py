"""Fig. 3 (PDF p. 5): Pd/Pa during infusion, first vs second measurement. The isolated dots only (_dots.isolated_dots).
Tick labels matched: x [0.6, 0.7, 0.8, 0.9, 1.0], y [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_scatter(image, [0.6, 0.7, 0.8, 0.9, 1.0], [0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
