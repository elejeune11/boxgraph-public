"""Fig. 2 (PDF p. 5), IMR panel: the bar heights, 1 women (red), 2 men (blue).

Read by the shared code in _bars.py. Tick labels matched: y 0, 5, 10, 15, 20, 25 (bottom to top).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("kobayashi2015_bars", Path(__file__).with_name("_bars.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_bars(image, [0, 5, 10, 15, 20, 25], ["women", "men"])
