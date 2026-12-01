"""ed2b: Extended Data Fig. 2b, % spread cells, bars 1-4: cRGD + nanodots (black), RGE + nanodots (green), cRGD - nanodots (orange), cRGD + nanodots + ab-a5b1 (blue). Read by the shared code _bars.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_bars', Path(__file__).with_name('_bars.py'))
_b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b)

YTICKS = [0, 20, 40, 60, 80, 100]
SPECS = [{"rgb": [33, 31, 32], "tol": 50, "x": 1}, {"rgb": [2, 166, 80], "tol": 70, "x": 2}, {"rgb": [252, 176, 64], "tol": 70, "x": 3}, {"rgb": [0, 173, 239], "tol": 70, "x": 4}]


def read(image, at):
    out = _b.bar_panel(image, YTICKS, SPECS)
    return [r for r in out if not at or any(abs(r["x"] - float(a)) < 1e-9 for a in at)]
