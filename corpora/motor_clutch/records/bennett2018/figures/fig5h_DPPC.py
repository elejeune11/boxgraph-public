"""Fig. 5(H), the red squares (DPPC) at 2 and 10 mol %, with SD bars (at 0.02 and 0.2 mol % they lie under the blue discs). Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0.4, 1.2, 2.0, 2.8], [0.01, 0.1, 1, 10], xlog=True)
    return K.read_markers(image, ax, 0, xs=list(at))
