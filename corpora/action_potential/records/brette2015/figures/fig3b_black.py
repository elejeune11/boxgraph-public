"""Fig. 3 B (PDF p. 6): normalized peak Na current against membrane potential; the black filled
circles (axonal Na channels inactivated, adapted from ref. 20). See _fig3b.py for the method."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("brette_fig3b", Path(__file__).with_name("_fig3b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_series(image, at, "black")
