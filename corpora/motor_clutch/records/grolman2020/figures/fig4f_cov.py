"""Fig. 4F, right panel (PDF p. 5): histogram of FAK cluster nearest-neighbour distance in the
covalent gel (blue hatched bars), read as a step curve at the requested distances
(_fig4f.steps_at)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_fig4f", Path(__file__).with_name("_fig4f.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.steps_at(image, [0, 1200, 2400, 3600, 4800, 6000], "navy", at)
