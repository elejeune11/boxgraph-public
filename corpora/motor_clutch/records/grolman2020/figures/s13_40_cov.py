"""SI Fig. S13 (right, 'Stress relaxation at 40% strain') (PDF p. 19): the blue (covalent) stress relaxation curve, drawn over the red and black ones, y in percent of the initial stress.  Read by the shared curve reader (_curve.py):
y ticks matched to the printed labels [0, 20, 40, 60, 80, 100], x (log) ticks to [0.01, 0.1, 1, 10, 100, 1000]; the band traced from x = 0.5."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_curve", Path(__file__).with_name("_curve.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, [0, 20, 40, 60, 80, 100], [0.01, 0.1, 1, 10, 100, 1000], at, "blue", 0.5, seed_y=80)
