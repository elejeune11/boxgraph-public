"""Fig. 6 (PDF p. 9): the red curve (less contractility), growth rate J/D against L/dc.

x from the axis lines (0 left, 10 right) and the inward ticks every 0.5; y from the box lines
(-0.5 bottom, 1.5 top) and the inward ticks every 0.1. Legend blanked.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[1765, 220, 2955, 730]],
 'color': (255, 0, 0),
 'others': [(0, 0, 255), (0, 255, 0), (255, 255, 255), (0, 0, 0)],
 'ref_width': 3170,
 'seed': (1499, 1772),
 'tol': 120,
 'x': {'hi_line': 10,
       'lo_line': 0,
       'tick_values': [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0,
                       8.5, 9.0, 9.5, 10.0]},
 'y': {'hi_line': 1.5,
       'lo_line': -0.5,
       'tick_values': [-0.5, -0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0,
                       1.1, 1.2, 1.3, 1.4, 1.5]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
