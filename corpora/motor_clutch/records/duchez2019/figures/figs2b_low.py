"""Fig. S2B (PDF p. 17): the 10/0.3 low-stiffness gradient bars (green). See _figs2b.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_figs2b", Path(__file__).with_name("_figs2b.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_series(image, 0)
