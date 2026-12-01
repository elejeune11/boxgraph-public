"""Fig. S3b (PDF p. 18): the green line (denser mesh) of the COMSOL plaque displacement against position.

Both axes from the light grey grid lines (grey pixels along at least 30% of the box),
matched in order to the printed labels (-0.4 ... 0.4; 0.5 ... 7).
Legend blanked; the blue diamonds of the control mesh lie on the line and have another colour.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[300, 50, 870, 230]],
 'color': (90, 180, 110),
 'grid': True,
 'grid_frac': 0.3,
 'grid_gray': (195, 245),
 'left_from': 200,
 'min_run': 2,
 'others': [(40, 40, 230), (255, 255, 255), (0, 0, 0), (200, 200, 200)],
 'ref_width': 1840,
 'seed': (1320, 1140),
 'thr': 185,
 'tol': 100,
 'x': {'labels': [-0.4, -0.2, 0.0, 0.2, 0.4]},
 'y': {'labels': [7, 6.5, 6, 5.5, 5, 4.5, 4, 3.5, 3, 2.5, 2, 1.5, 1, 0.5]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
