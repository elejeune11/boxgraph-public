"""ed3d_100: Extended Data Fig. 3d, black bars (100 nm), GFP-paxillin adhesion length at 30 and 150 kPa. Read by the shared code _bars.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_bars', Path(__file__).with_name('_bars.py'))
_b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b)

YTICKS = [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
SPECS = [{"rgb": [1, 1, 1], "tol": 60, "x": 30, "n": 0}, {"rgb": [1, 1, 1], "tol": 60, "x": 150, "n": 1},
         # the red bars, for the outline stroke the black bars are drawn with
         {"rgb": [254, 1, 0], "tol": 90, "x": 30, "n": 0, "ref": True},
         {"rgb": [254, 1, 0], "tol": 90, "x": 150, "n": 1, "ref": True}]


def read(image, at):
    out = _b.bar_panel(image, YTICKS, SPECS)
    return [r for r in out if not at or any(abs(r["x"] - float(a)) < 1e-9 for a in at)]
