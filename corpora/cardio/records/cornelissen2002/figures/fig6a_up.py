"""Fig. 6A (PDF p. 6): Normalized diameter, myogenic tone and flow-dependent dilation (triangles). Reading by the shared code in _dist.py (calibration and
curve or marker finding described there)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("cornelissen2002_dist", Path(__file__).with_name("_dist.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, [[0.0, 0.5, 1.0], [0.0, 0.3, 0.6], [0.0, 0.3, 0.6], [0.0, 0.5, 1.0]], 0, ["circle", "square", "up"], "up")
