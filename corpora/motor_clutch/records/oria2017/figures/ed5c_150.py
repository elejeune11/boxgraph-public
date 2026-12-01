"""ed5c_150: Extended Data Fig. 5c, red bins (150 kPa, 100 nm). Read by the shared code _bars.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_bars', Path(__file__).with_name('_bars.py'))
_b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b)

YTICKS = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
XTICKS = [0, 50, 100, 150, 200, 250, 300, 350]


def read(image, at):
    return _b.filled_bins(image, YTICKS, XTICKS, [237, 28, 36], 80)
