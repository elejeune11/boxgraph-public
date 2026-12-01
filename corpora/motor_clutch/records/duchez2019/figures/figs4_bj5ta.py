"""Fig. S4 (PDF p. 19): BJ-5ta fibroblast speed, box medians. See _figs4.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_figs4", Path(__file__).with_name("_figs4.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_panel(image, "bj5ta")
