"""f4f: Fig. 4f, adhesion length on 30 kPa, 100 nm, bars 1-2: control (black), 1 nM calyculin A (light grey). Read by the shared code _bars.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_bars', Path(__file__).with_name('_bars.py'))
_b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b)

# the 0.0 tick lies on the x axis line and is not seen as a tick: the four ticks above it are matched
YTICKS = [0.5, 1.0, 1.5, 2.0]
SPECS = [{"rgb": [0, 0, 0], "tol": 60, "x": 1}, {"rgb": [217, 217, 217], "tol": 25, "x": 2}]


def read(image, at):
    out = _b.bar_panel(image, YTICKS, SPECS)
    return [r for r in out if not at or any(abs(r["x"] - float(a)) < 1e-9 for a in at)]
