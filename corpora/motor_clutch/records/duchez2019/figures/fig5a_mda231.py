"""Fig. 5A (PDF p. 8): the MDA-MB-231 bars (blue, third in each group). See _fig5a.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_fig5a", Path(__file__).with_name("_fig5a.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_line(image, 2)
