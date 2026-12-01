"""Fig. 5C (PDF p. 9): adhesions per cell of miRneg (open bar, index 1) and N1G (filled bar, index 2), mean +/- SE.

y from the outward ticks of the left axis at 250-50 and the bottom axis line (0). Bar tops and
the upper error-bar caps; lower error-bar ends are hidden in the bars (mirrored).

Read by the shared code in _fig.py (see its docstring for the method and the intervals).
The hash pins _fig.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_fig.py")
SHARED_SHA256 = "a626f40eeb374c0db4044b121188a7ff236a99fafb6a55936521367488fe6c69"

SPEC = {'bars': [{'cols': [630, 1080], 'x': 1}, {'cols': [1335, 1800], 'filled': True, 'x': 2}],
 'major': 0.5,
 'ref_width': 1960,
 'tick_len': (15, 80),
 'ticks': 'out',
 'y': {'labels': [250, 200, 150, 100, 50, 0], 'y0_at_axis': True}}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_fig.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("cao2015_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_bars_spec(image, at, SPEC)
