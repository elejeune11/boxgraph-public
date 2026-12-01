"""Fig. 5(D), the blue line: the clutch model's adhesion size against ligand viscosity. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    ax = K.calibrate(image, [0, 10, 20, 30, 40, 50], [1e-05, 0.0001, 0.001, 0.01], xlog=True)
    return K.read_curve(image, ax, 230, list(at))
