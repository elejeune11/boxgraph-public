"""Fig. 10A (PDF p. 10): open circles: diameter change after adenosine, data of Jones et al. (18), redrawn. Reading by the shared code in _fig10.py (calibration and
curve or marker finding described there)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("cornelissen2002_fig10", Path(__file__).with_name("_fig10.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, "A", "open")
