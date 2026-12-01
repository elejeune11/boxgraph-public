"""Fig. 3(C), the twelve bars left to right: DOPC 1 control (blue), 2 (-) a5b1 (red), 3 (-) avb3 (green), 4 (-) a5b1/avb3 (purple); DPPC 5-8 and RGD-glass 9-12 in the same order; SD bars. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0, 1000, 2000, 3000, 4000])
    out = K.read_bars(image, ax)
    return out
