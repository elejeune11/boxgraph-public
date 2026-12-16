"""Fig. 3B (PDF p. 4): filled circles, Liao and Kuo d_anat = 255 um. Reading by the shared code in _fig3b.py (calibration and
marker or curve finding described there)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("cornelissen2002_fig3b", Path(__file__).with_name("_fig3b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, "circle")
