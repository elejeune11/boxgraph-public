"""Fig. 2 B (PDF p. 6): the rightmost Scheme III curve (phi = 1, the independent model), the
lowest ink in each column. See _fig2.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig2", Path(__file__).with_name("_fig2.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.read_outer(image, at, "bottom")
