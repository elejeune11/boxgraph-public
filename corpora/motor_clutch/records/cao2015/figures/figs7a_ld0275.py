"""Fig. S7 left (PDF p. 23): the red curve, L/dc = 0.275 (integrin force fi/fa against (x - L)/dc, continuum ECM).

x from the axis lines (-0.3 left, 0.0 right) and the inward ticks every 0.025; y from the box
lines (0.0 bottom, 1.0 top) and the inward ticks every 0.05. Legend blanked; the dashed
annotation arrows have other colours.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[1095, 480, 1525, 965]],
 'color': (255, 0, 0),
 'others': [(0, 0, 255), (0, 255, 0), (255, 255, 255), (0, 0, 0), (0, 112, 192), (146, 208, 80)],
 'ref_width': 1700,
 'seed': (1195, 290),
 'tol': 120,
 'x': {'hi_line': 0.0,
       'lo_line': -0.3,
       'tick_values': [-0.3, -0.275, -0.25, -0.225, -0.2, -0.175, -0.15, -0.125, -0.1, -0.075, -0.05, -0.025,
                       0.0]},
 'y': {'hi_line': 1.0,
       'lo_line': 0.0,
       'tick_values': [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75,
                       0.8, 0.85, 0.9, 0.95, 1.0]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
