"""Fig. 4 (PDF p. 6): Bland-Altman plot of Ti (degC): difference of the two measurements against
their average, every dot (_dots.black_dots). Tick labels matched: x [-6, -4, -2, 0] (mode 'faint'), y [-1, 0, 1]."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_bland_altman(image, [-6, -4, -2, 0], [-1, 0, 1], "faint", x_min_step=150.0)
