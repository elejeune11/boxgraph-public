"""SI Fig. S15a (PDF p. 20): hydrogel mass of the non-binding gel at day 0 and day 3 (s15a_mass.py)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_s15a", Path(__file__).with_name("s15a_mass.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_gel(image, "nb")
