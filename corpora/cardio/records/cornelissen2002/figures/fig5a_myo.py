"""Fig. 5A (PDF p. 6): the curve "Myo" (pressure-induced myogenic tone alone). Reading by the shared code in _fig5.py (calibration and
curve or marker finding described there)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("cornelissen2002_fig5", Path(__file__).with_name("_fig5.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_a(image, at, "myo")
