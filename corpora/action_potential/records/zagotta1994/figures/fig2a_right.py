"""Fig. 2 A (PDF p. 6): the rightmost Scheme II curve (the legend's L = 0.1; labelled 0.01 in the
figure), the lowest ink in each column. See _fig2.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig2", Path(__file__).with_name("_fig2.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.read_outer(image, at, "bottom")
