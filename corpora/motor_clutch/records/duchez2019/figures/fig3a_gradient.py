"""Fig. 3A (PDF p. 6): U87 FMI on the stiffness gradient (first, cyan bar), with its SE error bar.
Read by `read_bars_fill` in _kit.py (method in its docstring). x is the condition index:
1 gradient, 2 uniform soft, 3 uniform stiff; this reading keeps the first bar."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": ["0.08", "0.06", "0.04", "0.02", "0"], "n_bars": 3, "keep": [(0, 1)], "sat": 60}


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_bars_fill(image, CONFIG)
