"""Fig. 3D (PDF p. 7): the blue curve, Es = 25 kPa (growth rate J/D against L/dc, continuum ECM).

x from the axis lines (0 left, 10 right) and the inward ticks every 1; y from the top line (0.10)
and the y = 0 line drawn across the box (0.00), with the inward ticks every 0.01. Legend blanked.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[1575, 185, 2300, 685]],
 'color': (0, 50, 255),
 'others': [(255, 255, 255), (0, 0, 0)],
 'ref_width': 2420,
 'seed': (1327, 901),
 'tol': 120,
 'x': {'hi_line': 10, 'lo_line': 0, 'tick_values': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]},
 'y': {'hi_line': 0.1,
       'tick_values': [-0.02, -0.01, 0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1],
       'zero_line': 0.0}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
