"""Fig. 5A (PDF p. 9): the red curve (stiff nucleus), growth rate J/D against L/dc.

x from the axis lines (0 left, 5 right) and the inward ticks every 0.25; y from the box lines
(-0.5 bottom, 1.5 top) and the inward ticks every 0.25. Legend blanked.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[2430, 270, 3730, 1010]],
 'color': (255, 20, 20),
 'others': [(40, 90, 255), (255, 20, 20), (40, 240, 40), (255, 255, 255), (0, 0, 0)],
 'ref_width': 3950,
 'seed': (1916, 1294),
 'tol': 130,
 'x': {'hi_line': 5,
       'lo_line': 0,
       'tick_values': [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0, 3.25, 3.5, 3.75,
                       4.0, 4.25, 4.5, 4.75, 5.0]},
 'y': {'hi_line': 1.5, 'lo_line': -0.5, 'tick_values': [-0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
