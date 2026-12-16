"""Fig. 4 (PDF p. 6), Q (mL/min): the lower dotted limit-of-agreement line (bias - 1.96 SD),
read at the x positions asked (_dots.read_limit_line). Calibration as fig4_Q_pts."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_limit_line(image, [100, 200, 300, 400], [-200, -100, 0, 100, 200], "faint", "lower", at, x_min_step=150.0)
