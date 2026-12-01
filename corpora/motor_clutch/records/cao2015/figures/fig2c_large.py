"""Fig. 2C (PDF p. 6): the green curve (large FA: L >> 4Lc), normalized integrin force against x/L.

x from the axis lines (0.0 left, 1.0 right) and the long inward ticks at 0.2-0.8; y from the
top line (1.0) and the long inward ticks at 0.8, 0.6, 0.4, 0.2 and 0.0. Legend blanked.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[1260, 645, 2015, 1145]],
 'color': (0, 255, 0),
 'major': 0.5,
 'others': [(0, 0, 255), (255, 0, 0), (255, 255, 255), (0, 0, 0)],
 'ref_width': 2710,
 'seed': (1520, 1736),
 'tol': 120,
 'x': {'labels': [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 'x0_at_axis': True, 'x_end_at_axis': True},
 'y': {'labels': [1.0, 0.8, 0.6, 0.4, 0.2, 0.0], 'y_end_at_axis': True}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
