"""f1c: Fig. 1c, adhesion length on glass, bars 1-4: homogeneous cRGD (green), 30 nm (blue), 50 nm (red), 100 nm (black). Read by the shared code _bars.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_bars', Path(__file__).with_name('_bars.py'))
_b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b)

YTICKS = [0, 1, 2]
SPECS = [{"rgb": [0, 128, 0], "tol": 90, "x": 1}, {"rgb": [0, 0, 255], "tol": 90, "x": 2}, {"rgb": [255, 0, 0], "tol": 90, "x": 3}, {"rgb": [0, 0, 0], "tol": 60, "x": 4}]


def read(image, at):
    out = _b.bar_panel(image, YTICKS, SPECS)
    return [r for r in out if not at or any(abs(r["x"] - float(a)) < 1e-9 for a in at)]
