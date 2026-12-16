"""Fig. 12, Eq. A4 (PDF p. 13): the filled circles: y0_myo,i (middle right) calculated for the vessel groups of Liao and Kuo. Reading by the shared code in _fig12.py (calibration and
curve or marker finding described there)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("cornelissen2002_fig12", Path(__file__).with_name("_fig12.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_filled(image, at, "a4")
