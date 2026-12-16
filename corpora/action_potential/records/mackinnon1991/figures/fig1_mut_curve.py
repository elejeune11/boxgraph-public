"""Fig. 1 (p. 2): the D431N fitted curve (light, dash-dotted, near the top), traced from a
seeds at about 70, 40 and 20 nM (the dashes leave gaps). See _f1.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, seeds=[(3049, 250), (2010, 194), (1317, 146)], thr=210, bridge=60)
