"""Fig. 5 B (PDF p. 12): the unfilled symbols, the faster forward rate of Scheme V for each of five
patches. See _fig5b_pts.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig5b_pts", Path(__file__).with_name("_fig5b_pts.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.unfilled(image)
