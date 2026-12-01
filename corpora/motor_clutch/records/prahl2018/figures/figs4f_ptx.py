"""Fig. S4F (PDF p. 30): simulated traction force, blue curve (nmotor = 600, nclutch = 450, nx-link = 450)

Read by `read_line` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, the ink colour of the curve (the opening removes the blue label text) and the x at which
tracing starts.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {'ylabels': [0, 200, 400, 600, 800, 1000, 1200], 'xlabels': [0.1, 1, 10, 100], 'xscale': 'log10', 'max_width': 60, 'tick_tol': 8, 'xmajor_len': 30, 'rgb': [20, 20, 240], 'tol': 90, 'open': 11, 'seed_x': 0.15}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_line(image, at, CONFIG)
