"""Fig. 3, 13N-ammonia stress panel (PDF p. 4): the red line, arterial blood activity. See _fig3.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig3", Path(__file__).with_name("_fig3.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.arterial(image, at)
