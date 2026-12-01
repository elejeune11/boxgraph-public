"""Fig. S7 right (PDF p. 23): the blue curve, L/dc = 10 (integrin force fi/fa against (x - L)/dc, continuum ECM).

x from the axis lines (-12 left, 0 right) and the inward ticks every 2; y from the top line (0.5)
and the long inward ticks at 0.4-0.0. Legend blanked; the red and green curves (L/dc = 10.5, 11)
lie under the blue one and are not read.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[370, 120, 700, 600]],
 'color': (0, 0, 255),
 'others': [(255, 0, 0), (0, 255, 0), (255, 255, 255), (0, 0, 0), (0, 112, 192), (146, 208, 80)],
 'ref_width': 1640,
 'seed': (1500, 800),
 'tol': 120,
 'x': {'hi_line': 0, 'lo_line': -12, 'tick_values': [-12, -10, -8, -6, -4, -2, 0]},
 'y': {'labels': [0.5, 0.4, 0.3, 0.2, 0.1, 0.0], 'y_end_at_axis': True}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
