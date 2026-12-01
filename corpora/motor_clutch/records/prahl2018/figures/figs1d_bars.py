"""Fig. S1D (PDF p. 25): histogram of frame-to-frame length changes of one EB1-tracked microtubule end (grey bars with black outlines)

Read by `read_bars_on_ticks` in _kit2.py (method and intervals in its docstring): bar heights by
_kit.py's `read_bar_tops`, each bar placed at its centre on the x axis calibrated from the tick
marks found (every 25 nm; every second tick is labelled). CONFIG holds only what the code cannot
find by itself: the printed tick labels and the number of bars.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit2.py")
CONFIG = {'ylabels': [0, 0.05, 0.1, 0.15, 0.2, 0.25], 'xlabels': [-50, 0, 50, 100], 'xevery': 2, 'n_bars': 8, 'ink': 235, 'min_width': 20, 'min_height': 6}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit2", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_bars_on_ticks(image, at, CONFIG)
