"""Fig. 3C (PDF p. 7): the blue curve, ks = 10 pN/nm (growth rate J/D against L/dc, fibrous ECM), read at the x positions
of fig3a_at3c to compare the two curves.

x from the axis lines (0 left, 30 right) and the inward ticks every 5; y from the box lines
(-0.5 bottom, 1.0 top) and the inward ticks every 0.1. Legend blanked.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[1420, 205, 2200, 830]],
 'color': (0, 0, 255),
 'others': [(255, 0, 0), (0, 255, 0), (255, 255, 255), (0, 0, 0)],
 'ref_width': 2320,
 'seed': (1679, 1195),
 'tol': 120,
 'x': {'hi_line': 30, 'lo_line': 0, 'tick_values': [0, 5, 10, 15, 20, 25, 30]},
 'y': {'hi_line': 1.0,
       'lo_line': -0.5,
       'tick_values': [-0.5, -0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
