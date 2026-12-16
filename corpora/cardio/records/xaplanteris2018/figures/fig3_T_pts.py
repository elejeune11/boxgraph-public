"""Fig. 3 (PDF p. 5): T (degC), first vs second measurement. The isolated dots only (_dots.isolated_dots).
Tick labels matched: x [-3, -2, -1, 0], y [-3, -2, -1, 0]."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_scatter(image, [-3, -2, -1, 0], [-3, -2, -1, 0])
