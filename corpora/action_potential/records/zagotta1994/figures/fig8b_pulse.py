"""Fig. 8 B (PDF p. 20): the unfilled circles with error bars, normalized Po from peak currents
during the pulse. See _fig8b.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig8b", Path(__file__).with_name("_fig8b.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.open_circles(image)
