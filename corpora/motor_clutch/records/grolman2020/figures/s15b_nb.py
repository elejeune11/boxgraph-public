"""SI Fig. S15b (PDF p. 20): fluorescence ratio of the non-binding gel at 0, 24, 72 h (s15b_fluor.py)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_s15b", Path(__file__).with_name("s15b_fluor.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_gel(image, "nb")
