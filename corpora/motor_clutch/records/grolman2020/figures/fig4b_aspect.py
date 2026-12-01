"""Fig. 4B (PDF p. 5): cell aspect ratio in the 3.6 kPa gels, log axis labelled 1 ... 9.
Boxes left to right: non-binding (black), dynamic (red), covalent (blue).  x is the gel's
category position (0 covalent, 2 dynamic, 3 non-binding)."""
import importlib.util
from pathlib import Path


def _box():
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    picks = [(0, 0, 3.0, "black"), (0, 1, 2.0, "red"), (0, 2, 0.0, "blue")]
    return _box().read(image, [1, 2, 3, 4, 5, 6, 7, 8, 9], picks, scale="log10")
