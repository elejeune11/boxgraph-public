"""Fig. 5(G), the blue line 'Low Viscosity': model adhesion size against number of ligands. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0, 20, 40, 60], [10, 20, 30, 40, 50], xlog=False)
    return K.read_curve(image, ax, 230, list(at))
