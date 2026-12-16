"""Fig. 7 (p. 7): the lowest trace (before 100 nM TTX), late inward current: lower envelope above -0.7 mA/cm2 (the panel's label lies below). See _fig7.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_env(image, at, -0.7, -0.1, "low", "lowest trace: control before TTX (caption)")
