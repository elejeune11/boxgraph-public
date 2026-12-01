"""Fig. 8A (PDF p. 10): FMI of DMSO control U87 cells (green bars) on soft, medium, stiff. See _fig8.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_fig8", Path(__file__).with_name("_fig8.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_series(image, "8a", 0)
