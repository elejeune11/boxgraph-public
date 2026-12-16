"""Fig. 1B: the filled triangle (group A) at hyperemia, its APV indexed by its gradient; shared code in _fig1b.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("meuwissen2001_fig1b", Path(__file__).with_name("_fig1b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_kind(image, "filled_triangle", "hyp", swap=True)
