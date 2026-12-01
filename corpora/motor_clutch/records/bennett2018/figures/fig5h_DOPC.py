"""Fig. 5(H), the blue discs (DOPC) at 0.2 and 2 mol %, with SD bars (at 0.02 and 10 mol % they are too small and overlapped to separate reliably from the red ones). Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0.4, 1.2, 2.0, 2.8], [0.01, 0.1, 1, 10], xlog=True)
    return K.read_markers(image, ax, 230, xs=list(at))
