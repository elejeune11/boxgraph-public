"""Fig. 6D (PDF p. 11): CMS-predicted random motility coefficient, PTX set (blue triangles, blue SEM bars)

Read by `read_coloured_points_anchored` in _kit2.py: _kit.py's `read_coloured_points` on axes from
`calibrate_anchored` (the markers at ksub = 0.01 sit on the y axis and hide a tick). CONFIG holds
only what the code cannot find by itself: the printed tick labels and the ink colour of the series.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit2.py")
CONFIG = {'ylabels': [0, 2, 4, 6, 8, 10], 'xlabels': [0.01, 0.1, 1, 10, 100], 'xscale': 'log10', 'max_width': 60, 'xmajor_len': 30, 'rgb': [0, 48, 240], 'open': 15, 'min_area': 200, 'xtol': 25}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit2", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_coloured_points_anchored(image, at, CONFIG)
