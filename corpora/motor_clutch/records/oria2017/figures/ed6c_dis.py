"""ed6c_dis: Extended Data Fig. 6c, red bins (disordered, 50 nm). Read by the shared code _bars.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_bars', Path(__file__).with_name('_bars.py'))
_b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b)

YTICKS = [0, 10, 20, 30, 40, 50, 60]
# the 0 tick lies under the y axis line and is not seen as a tick: the five ticks right of it are matched
XTICKS = [20, 40, 60, 80, 100]


def read(image, at):
    return _b.filled_bins(image, YTICKS, XTICKS, [237, 28, 36], 80)
