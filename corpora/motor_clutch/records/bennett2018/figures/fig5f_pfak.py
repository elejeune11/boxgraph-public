"""Fig. 5(F), the three bars: 1 DOPC, 2 DPPC, 3 glass, with SD bars. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0, 10000000.0, 20000000.0, 30000000.0, 40000000.0, 50000000.0])
    out = K.read_bars(image, ax)
    return out
