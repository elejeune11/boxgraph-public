"""Fig. S4C (PDF p. 30): simulated traction force against motor number at nclutch = 750, ksub = 10 pN/nm (red curve)

Read by `read_line_box` in _kit2.py: _kit.py's `read_line` on axes from `calibrate_box` (a closed
MATLAB box whose corners carry the end labels: y 0 and 1400, x 10^2 and 10^4). CONFIG holds only
what the code cannot find by itself: the printed tick labels, the ink colour of the curve and the x
at which tracing starts.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit2.py")
CONFIG = {'ylabels': [0, 200, 400, 600, 800, 1000, 1200, 1400], 'xlabels': [100, 1000, 10000], 'xscale': 'log10', 'rgb': [240, 20, 20], 'tol': 90, 'open': 5, 'seed_x': 150, 'max_gap': 20}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit2", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_line_box(image, at, CONFIG)
