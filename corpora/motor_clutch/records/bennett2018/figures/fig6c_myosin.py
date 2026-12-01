"""Fig. 6(C), the three bars (sarcomeric-myosin-positive cells): 1 DOPC, 2 DPPC, 3 glass, with SD bars. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0, 20, 40, 60, 80])
    out = K.read_bars(image, ax)
    return out
