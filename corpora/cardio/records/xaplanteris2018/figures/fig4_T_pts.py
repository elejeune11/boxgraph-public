"""Fig. 4 (PDF p. 6): Bland-Altman plot of T (degC): difference of the two measurements against
their average, every dot (_dots.black_dots). Tick labels matched: x [-2.0, 0.0] (mode 'dark'), y [-0.6, -0.4, -0.2, 0.0, 0.2]. Only the -2.0 and 0.0 x ticks are clear of the dots; the -1.5 tick, a gray column between dashes,
sits where these two put it (column 1062)."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_bland_altman(image, [-2.0, 0.0], [-0.6, -0.4, -0.2, 0.0, 0.2], "dark", x_min_step=1200.0)
