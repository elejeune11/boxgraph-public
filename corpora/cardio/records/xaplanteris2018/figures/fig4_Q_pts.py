"""Fig. 4 (PDF p. 6): Bland-Altman plot of Q (mL/min): difference of the two measurements against
their average, every dot (_dots.black_dots). Tick labels matched: x [100, 200, 300, 400] (mode 'faint'), y [-200, -100, 0, 100, 200]."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_bland_altman(image, [100, 200, 300, 400], [-200, -100, 0, 100, 200], "faint", x_min_step=150.0)
