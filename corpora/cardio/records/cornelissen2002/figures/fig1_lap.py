"""Fig. 1 (PDF p. 3): the straight line T*laplace at 60 mmHg. Reading by the shared code in _fig1.py (calibration and tracing
described there). Tick labels matched: x 0.0-1.0 by 0.2; y 0, 1, 2."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("cornelissen2002_fig1", Path(__file__).with_name("_fig1.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, "lap")
