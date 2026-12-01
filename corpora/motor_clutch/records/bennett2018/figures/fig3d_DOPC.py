"""Fig. 3(D), the blue discs (DOPC) at 0.02, 0.2, 2 and 10 mol % RGD-lipid, with SD bars. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0, 500, 1000, 1500, 2000, 2500], [0.01, 0.1, 1, 10], xlog=True)
    return K.read_markers(image, ax, 230, xs=list(at))
