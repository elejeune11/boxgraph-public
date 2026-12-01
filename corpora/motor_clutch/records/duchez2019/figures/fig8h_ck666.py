"""Fig. 8H (PDF p. 10): percent of CK-666 treated U87 cells (red bars) blebbing, lamellipodial/filopodial, both. See _fig8.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_fig8", Path(__file__).with_name("_fig8.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_series(image, "8h", 1)
