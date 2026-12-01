"""Fig. 3A (PDF p. 6): U87 FMI on uniform soft (red) and uniform stiff (blue) gels, with SE error
bars. Read by `read_bars_fill` in _kit.py. x is the condition index: 2 uniform soft, 3 uniform stiff."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": ["0.08", "0.06", "0.04", "0.02", "0"], "n_bars": 3, "keep": [(1, 2), (2, 3)], "sat": 60}


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_bars_fill(image, CONFIG)
