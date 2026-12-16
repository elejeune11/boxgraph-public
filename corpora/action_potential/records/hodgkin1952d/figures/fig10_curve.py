"""Fig. 10: the smooth curve of eqn. (25), markers erased, followed from three seeds picked by eye
on the crop (the foot, the steep part, the plateau). See _fig10.py, _g.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.curve(image, at, F.CSPEC, [(-60, 0.004, -106, -35), (-5, 0.4, -35, 25), (40, 0.995, 25, 58)])
