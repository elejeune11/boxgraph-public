"""Fig. 4A (PDF p. 7): U87 FMI perpendicular to the gradient (stippled bars) on the soft, medium
and stiff regions, with their SE error bars. Read by `read_bars` in _kit.py (method in its
docstring). x is the region index: 1 soft, 2 medium, 3 stiff."""
import importlib.util
from pathlib import Path

# the -0.05 tick is drawn off the even spacing of the others (about 0.006 too high): left out
CONFIG = {"ylabels": ["0.15", "0.10", "0.05", "0", None], "n_bars": 6,
          "keep": [(1, 1), (3, 2), (5, 3)], "error_bars": True}


def _kit():
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def read(image, at):
    return _kit().read_bars(image, CONFIG)
