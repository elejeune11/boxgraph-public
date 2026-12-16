"""Fig. 6 (PDF p. 6): the solid black line, Eq. 4 fitted to the healthy volunteers. See _fig6.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig6", Path(__file__).with_name("_fig6.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.black(image, at)
