"""Fig. 4F, left panel (PDF p. 5): histogram of FAK cluster nearest-neighbour distance in the
non-binding gel (black hatched bars), read as a step curve at the requested distances
(_fig4f.steps_at)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_fig4f", Path(__file__).with_name("_fig4f.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.steps_at(image, [0, 200, 400, 600, 800, 1000], "black", at)
