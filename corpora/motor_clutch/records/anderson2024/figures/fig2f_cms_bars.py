"""Fig. 2F (PDF p. 7): simulated RMC against the total number of clutches, black markers with their
error bars. Markers by _cms_points.py, bars by _cms_bars.py (see its docstring); the hash pins it."""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_cms_bars.py")
SHARED_SHA256 = "45135651ab4f1c72111cdc3d1fceba3fe2a5b03c506c361c1530b671f644bbc2"

SPEC = {'marker_px': 40,
 'xlabels': [0, 500, 1000, 1500, 2000],
 'ylabels': [2.0, 1.5, 1.0, 0.5, 0.0]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_cms_bars.py changed: re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("_cms_bars", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_bars(image, SPEC)
