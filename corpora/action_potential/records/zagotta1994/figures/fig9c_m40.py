"""Fig. 9 C (PDF p. 21), -40 mV panel: the cumulative first-latency curve. See _fig9c.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig9c", Path(__file__).with_name("_fig9c.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.read_curve(image, at)
