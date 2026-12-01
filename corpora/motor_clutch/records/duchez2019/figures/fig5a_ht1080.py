"""Fig. 5A (PDF p. 8): the HT1080 bars (purple, fourth in each group). See _fig5a.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_fig5a", Path(__file__).with_name("_fig5a.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_line(image, 3)
