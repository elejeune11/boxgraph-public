"""Fig. 4B (PDF p. 7): proportion of U87 cells moving forward (toward the stiff side; the dark lower
part of each stacked bar) on the soft, medium and stiff regions. Read by `read_stacked` in _kit.py.
x is the region index: 1 soft, 2 medium, 3 stiff."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": ["1", "0.8", "0.6", "0.4", "0.2", "0"], "n_bars": 3, "xs": [1, 2, 3], "axis_frac": 0.5}


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_stacked(image, CONFIG)
