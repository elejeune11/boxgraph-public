"""Fig. 5 B (PDF p. 12): the lower straight line (exponential fit to the slower forward rate,
filled symbols). Method: fig5b_lines.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig5b", Path(__file__).with_name("fig5b_lines.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.read_line(image, at, "lower")
