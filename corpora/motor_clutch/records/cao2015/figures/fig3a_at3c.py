"""Fig. 3A (PDF p. 7): the blue growth-rate curve J/D against L/dc (generic shape), read at the x positions
of fig3c_ks10_at3a to compare the two curves.

x from the axis lines (0 left, 10 right) and the inward ticks every 1; y from the box lines
(-0.5 bottom, 1.0 top) and the inward ticks every 0.25. Coloured backgrounds are not the curve's colour.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'color': (20, 40, 255),
 'others': [(130, 228, 200), (250, 170, 165), (255, 0, 0), (0, 200, 100), (255, 255, 255), (0, 0, 0)],
 'ref_width': 4900,
 'seed': (2315, 710),
 'tol': 110,
 'x': {'hi_line': 10, 'lo_line': 0, 'tick_values': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]},
 'y': {'hi_line': 1.0, 'lo_line': -0.5, 'tick_values': [-0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
