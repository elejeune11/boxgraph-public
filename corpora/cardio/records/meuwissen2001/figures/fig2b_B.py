"""Fig. 2B: the black bars (group B), relative frequency per 0.5-wide bin, read at the bin centres; shared code in _fig2b.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("meuwissen2001_fig2b", Path(__file__).with_name("_fig2b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.bars(image, at, "B")
