"""Fig. E10 (page 35): the bold blue line with filled dots (New Model): the new model's normalised steady-state current under Pr4 (Cell 5). The method is in _rings.py beside this file; the labels below
are the printed tick labels matched to the ticks found (the 0.2 tick is covered by markers on both sides and is not used)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_rings", Path(__file__).with_name("_rings.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_rings(image, [float(a) for a in at], [-100, -50, 0, 50], [0, 0.4, 0.6, 0.8, 1], "blue")
