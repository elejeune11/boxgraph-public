"""Fig. 4 (PDF p. 6): Bland-Altman plot of Pd/Pa during infusion: difference of the two measurements against
their average, every dot (_dots.black_dots). Tick labels matched: x [0.7, 0.8, 0.9, 1.0, 1.1] (mode 'plain'), y [-0.15, -0.1, -0.05, 0.0, 0.05, 0.1]."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_bland_altman(image, [0.7, 0.8, 0.9, 1.0, 1.1], [-0.15, -0.1, -0.05, 0.0, 0.05, 0.1], "plain", x_min_step=150.0)
