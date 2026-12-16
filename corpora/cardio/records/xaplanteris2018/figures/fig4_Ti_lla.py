"""Fig. 4 (PDF p. 6), Ti (degC): the lower dotted limit-of-agreement line (bias - 1.96 SD),
read at the x positions asked (_dots.read_limit_line). Calibration as fig4_Ti_pts."""
import importlib.util
from pathlib import Path


def _mod(name):
    spec = importlib.util.spec_from_file_location("xaplanteris2018" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod("_dots").read_limit_line(image, [-6, -4, -2, 0], [-1, 0, 1], "faint", "lower", at, x_min_step=150.0)
