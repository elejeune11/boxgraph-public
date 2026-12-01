"""Fig. 4, right (PDF p. 6): the solid symbols (all three shapes), the dimeric PSGL-1 data rescaled
by Eq. 18 to a single bond. The marker at the origin lies on the axes and is not read.

Read by the shared code in _bw.py (see its docstring); the hash pins _bw.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_bw.py")
SHARED_SHA256 = "9604f20c07dd690861803c91856ecbe49faf7771bb23cd0f9136c6bd0ac9b1b7"

SPEC = {"kind": "markers", "fill": "filled", "x": [10, 20, 30, 40], "y": [0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1],
        "marker": 56, "open_frac": 0.18, "blank": [[700, 0, 1700, 160]]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_bw.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("pereverzev2005_bw", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
