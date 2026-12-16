"""Fig. 5 (PDF p. 6), Hyperemia panel: one point per drawn segment, x = Pd/Pa without the
catheter, y = with it (_fig5.read_panel). Tick labels matched: y 0.7, 0.8, 0.9, 1.0."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_fig5").read_panel(image, 1)
