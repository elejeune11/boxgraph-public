"""Fig. 2F (PDF p. 7): simulated RMC against the total number of clutches (black markers).
Read by the shared code in _cms_points.py (see its docstring for the method); the hash pins it."""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_cms_points.py")
SHARED_SHA256 = "afd805deb507f02369340ef80a87bb2aedc99f60a60095f8efac1df3d600e04d"

SPEC = {'marker_px': 40,
 'xlabels': [0, 500, 1000, 1500, 2000],
 'ylabels': [2.0, 1.5, 1.0, 0.5, 0.0]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_cms_points.py changed: re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("_cms_points", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_markers(image, **SPEC)
