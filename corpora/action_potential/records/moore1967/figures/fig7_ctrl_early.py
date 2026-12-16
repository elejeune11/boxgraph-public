"""Fig. 7 (p. 7): the lowest trace (before 100 nM TTX) around its early inward peak: lower envelope. See _fig7.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_env(image, at, -2.3, 0.6, "low", "lowest trace: control before TTX (caption)")
