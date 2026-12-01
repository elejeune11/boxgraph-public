"""Fig. 2B (PDF p. 6): the green curve, Es = 30 kPa (continuum-ECM keff against FA size).

x from the axis lines (0 left, 3 right) and the long inward ticks at 1 and 2; y from the
box lines (0.0 bottom, 0.4 top) and the equal inward ticks every 0.05. Legend and inset blanked.

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'blank': [[1780, 940, 2400, 1610], [760, 1030, 1450, 1510]],
 'color': (0, 255, 0),
 'others': [(0, 0, 255), (255, 0, 0), (255, 255, 255), (0, 0, 0)],
 'ref_width': 2620,
 'seed': (1840, 347),
 'tol': 120,
 'x': {'labels': [0, 1, 2, 3], 'x0_at_axis': True, 'x_end_at_axis': True},
 'y': {'hi_line': 0.4, 'lo_line': 0.0, 'tick_values': [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4]}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
