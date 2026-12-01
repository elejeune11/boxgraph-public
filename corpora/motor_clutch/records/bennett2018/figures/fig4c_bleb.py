"""Fig. 4(C), the three 'Blebbistatin' bars: 1 DOPC (blue), 2 DPPC (red), 3 glass (green), with SD bars. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0, 20, 40, 60])
    out = K.read_bars(image, ax)
    out = out[3:6]
    for i, r in enumerate(out, 1):
        r["x"] = i
    return out
