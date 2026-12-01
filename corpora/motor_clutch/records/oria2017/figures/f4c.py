"""f4c: Fig. 4c, adhesion length on 150 kPa, 100 nm, bars 1-3: control (black), 5 uM (grey), 15 uM blebbistatin (light grey). Read by the shared code _bars.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_bars', Path(__file__).with_name('_bars.py'))
_b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b)

YTICKS = [0, 0.5, 1.0, 1.5, 2.0]
SPECS = [{"rgb": [0, 0, 0], "tol": 60, "x": 1}, {"rgb": [128, 128, 128], "tol": 40, "x": 2}, {"rgb": [191, 191, 191], "tol": 30, "x": 3}]


def read(image, at):
    out = _b.bar_panel(image, YTICKS, SPECS)
    return [r for r in out if not at or any(abs(r["x"] - float(a)) < 1e-9 for a in at)]
