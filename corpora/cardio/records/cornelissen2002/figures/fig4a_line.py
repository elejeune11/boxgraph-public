"""Fig. 4A (PDF p. 5): the solid line, Eq. 6 fitted through the pooled data. Reading by the shared code in _fig4.py (calibration and
curve or marker finding described there)."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("cornelissen2002_fig4", Path(__file__).with_name("_fig4.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_line_a(image, at)
