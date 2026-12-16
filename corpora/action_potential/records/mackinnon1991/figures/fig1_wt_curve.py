"""Fig. 1 (p. 2): the wild-type fitted curve (solid, ending at 40 nM), traced from seeds on
its tail (about 30 nM, right of the 'WT' label), at about 12 nM and at about 5 nM (the line
is broken by the markers and by a gap near 10 nM). See _f1.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, seeds=[(1661, 2030), (1036, 1760), (793, 1350)])
