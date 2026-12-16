"""Fig. 11A, Adenosine (PDF p. 11): open circles: velocity after adenosine, data of Stepp et al. (40). Reading by the shared code in _fig10.py (calibration and
curve or marker finding described there)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("cornelissen2002_fig10", Path(__file__).with_name("_fig10.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, "11A", "open")
