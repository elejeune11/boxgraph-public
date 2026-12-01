"""Fig. S2A (PDF p. 17): the 10/0.3 low-stiffness gradient gel profile (green dots). See _figs2a.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_figs2a", Path(__file__).with_name("_figs2a.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_series(image, "low")
