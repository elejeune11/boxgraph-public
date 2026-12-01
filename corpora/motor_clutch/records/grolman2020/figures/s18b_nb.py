"""SI Fig. S18b (PDF p. 23): cells per 0.022 mm^3 in the non-binding gel at 0, 72, 168 h (s18b_cells.py)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_s18b", Path(__file__).with_name("s18b_cells.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_gel(image, "nb")
