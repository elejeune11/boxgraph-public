"""Fig. 2A (PDF p. 6): the green curve, ks = 50 pN/nm (keff of Eqs. 6-7 against FA size).

x from the axis lines (0 at the left line, 3 at the right line) and the long inward ticks
at 1 and 2; y from the box lines (0.0 at the bottom, 2.5 at the top) and the equal inward
ticks every 0.1. Legend and inset drawing blanked.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[1750, 140, 2500, 820], [670, 1310, 1250, 1650]],
 'color': (0, 255, 0),
 'others': [(0, 0, 255), (255, 0, 0), (255, 255, 255), (0, 0, 0)],
 'ref_width': 2650,
 'seed': (1862, 925),
 'tol': 120,
 'x': {'labels': [0, 1, 2, 3], 'x0_at_axis': True, 'x_end_at_axis': True},
 'y': {'hi_line': 2.5,
       'lo_line': 0.0,
       'tick_values': [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6,
                       1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
