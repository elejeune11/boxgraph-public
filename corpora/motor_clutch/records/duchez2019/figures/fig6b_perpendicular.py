"""Fig. 6B (PDF p. 8): mean displacement perpendicular to the gradient (triangles) vs time. See _fig6.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_fig6", Path(__file__).with_name("_fig6.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_panel(image, at, "b", "perpendicular")
