"""Fig. 3 (PDF p. 5): the hyperemic Tmn bars, 1 women (light red), 2 men (light blue). Code in _fig3.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("kobayashi2015_fig3", Path(__file__).with_name("_fig3.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_series(image, "hyperemic")
