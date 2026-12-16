"""Fig. 16 C (PDF p. 29): the dashed line, the prediction of the model of Fig. 17. See _fig16c.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig16c", Path(__file__).with_name("_fig16c.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.line(image, at, "dashed")
