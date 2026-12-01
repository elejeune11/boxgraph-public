"""Fig. 5B (PDF p. 9): simulated traction force, darkest cyan (jagged) curve (nx-link = 750, kMT = 1 pN/nm)

Read by `read_colour_band` in _kit2.py (method and intervals in its docstring): the curve's vertical
steps and the black arrow crossing it stop a column-by-column trace, so each value is the median row
of this colour in a narrow band of columns. CONFIG holds only what the code cannot find by itself:
the printed tick labels, matched in order to the tick marks found, and the ink colour of the series
(the same colour as the nx-link = 750 curve read in Fig. 5C; the tolerance keeps the lighter cyan
curves out). The minor x ticks below 1 merge into one wide run at this resolution, so runs up to
120 px wide are accepted as ticks.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit2.py")
CONFIG = {'ylabels': [0, 200, 400, 600, 800, 1000, 1200, 1400], 'xlabels': [0.1, 1, 10, 100], 'xscale': 'log10', 'max_width': 120, 'tick_tol': 8, 'xmajor_len': 30, 'tol': 30, 'rgb': [36, 128, 148], 'band': 4, 'min_px': 10}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit2", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_colour_band(image, at, CONFIG)
