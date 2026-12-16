"""Fig. 6 (PDF p. 6): the green line, best fit to the data from CAD subjects. See _fig6.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig6", Path(__file__).with_name("_fig6.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.green(image, at)
