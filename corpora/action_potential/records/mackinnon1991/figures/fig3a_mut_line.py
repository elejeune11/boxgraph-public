"""Fig. 3a (p. 3): the straight line through the D431N points (Eq. 4 transformed, slope
-1/K_n), traced from seeds at about 20, 70, 125, 200 and 275 nM (the line is broken at the
blanked circles and in its dashes). See _f3a.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f3a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f3a.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, seeds=[(900, 156), (1462, 260), (2080, 374), (2921, 529), (3780, 685)], thr=200)
