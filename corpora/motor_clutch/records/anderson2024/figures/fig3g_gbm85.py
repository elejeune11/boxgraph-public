"""Fig. 3G (PDF p. 9): GBM85 (orange), RMC in brain slices at Control, 5 uM, 10 uM, 50 uM blebbistatin (-FBS lines).
Read by the shared code in _points.py (see its docstring for the method); the hash pins it."""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_points.py")
SHARED_SHA256 = "755c045e83bdd698ee670d1cfe78a9f38bb750a52a8a94c3aee4333f8e1f01d5"

SPEC = {'marker_px': 40,
 'n_cat': 4,
 'palette': {'black': (20, 20, 20),
             'blue': (12, 12, 200),
             'cyan': (30, 235, 225),
             'green': (12, 100, 12),
             'magenta': (240, 15, 240),
             'orange': (225, 135, 55),
             'red': (240, 15, 15)},
 'target': 'orange',
 'ylabels': [0.04, 0.03, 0.02, 0.01, 0.0],
 'ylog': False}


def read(image, at):
    data = SHARED.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_points.py changed: re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("_points", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_series(image, **SPEC)
