"""Fig. 3(A), the three bars left to right: 1 DOPC (blue), 2 DPPC (red), 3 RGD-glass (green), with SD bars. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0, 500, 1000, 1500, 2000])
    out = K.read_bars(image, ax)
    return out
