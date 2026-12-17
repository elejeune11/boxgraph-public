"""Fig. E9 (page 35): the pure green line with rings, under which the caption says the New Model curve lies (indistinguishable from the Wang, Di Veroli and Mazhari curves): the new model's normalised peak current under Pr4 (Cell 5). The method is in _rings.py beside this file; the labels below
are the printed tick labels matched to the ticks found (frame edges -100 and 50, 0 and 1)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_rings", Path(__file__).with_name("_rings.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_rings(image, [float(a) for a in at], [-100, -50, 0, 50], [0, 0.2, 0.4, 0.6, 0.8, 1], "green")
