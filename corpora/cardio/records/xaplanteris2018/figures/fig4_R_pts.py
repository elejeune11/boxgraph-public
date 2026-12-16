"""Fig. 4 (PDF p. 6): Bland-Altman plot of R (mmHg/L/min): difference of the two measurements against
their average, every dot (_dots.black_dots). Tick labels matched: x [1000, 1500, 2000] (mode 'plain'), y [-500, 0, 500]. The 500 x tick lies inside the dot cloud; 1000, 1500, 2000 are used."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_bland_altman(image, [1000, 1500, 2000], [-500, 0, 500], "plain", x_min_step=150.0)
