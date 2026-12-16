"""Fig. 8: the smooth curve of eqn. (22), markers erased, followed from two seeds picked by eye on
the crop (on the plateau and on the steep part). See _fig8.py, _g.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.curve(image, at, F.CSPEC, [(-80, 0.99, -112, -44), (-22, 0.43, -44, 15)])
