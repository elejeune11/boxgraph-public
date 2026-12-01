"""Fig. S6 top (PDF p. 22): the blue curve, dc = 0.1 um (growth rate J/D against FA size).

x from the axis lines (0 left, 5 right) and the inward ticks every 0.2; y from the box lines
(-0.1 bottom, 0.3 top) and the inward ticks every 0.02. Label box blanked.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[1640, 130, 2250, 310]],
 'color': (0, 0, 255),
 'others': [(255, 255, 255), (0, 0, 0)],
 'ref_width': 2410,
 'seed': (1209, 699),
 'tol': 140,
 'x': {'hi_line': 5,
       'lo_line': 0,
       'tick_values': [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.2,
                       3.4, 3.6, 3.8, 4.0, 4.2, 4.4, 4.6, 4.8, 5.0]},
 'y': {'hi_line': 0.3,
       'lo_line': -0.1,
       'tick_values': [-0.1, -0.08, -0.06, -0.04, -0.02, 0.0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.14, 0.16,
                       0.18, 0.2, 0.22, 0.24, 0.26, 0.28, 0.3]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
