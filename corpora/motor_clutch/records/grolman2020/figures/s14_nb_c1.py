"""SI Fig. S14, left panel 'Non-Binding' (PDF p. 20): cycle 1 (dark grey) of the repeated stress
relaxation, read at the requested times by _s14.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_s14", Path(__file__).with_name("_s14.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_cycle(image, 1, at)
