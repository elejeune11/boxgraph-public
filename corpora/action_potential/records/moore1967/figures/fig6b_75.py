"""Fig. 6 (p. 7), centre: K sea water + 100 nM TTX, the 75 mV trace (it ends above its label near 8.5 ms): lower envelope between -1.82 and -1.1 mA/cm2 (its label lies below). See _fig6.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_env(image, at, "centre", -1.82, -1.1, "low", "75 mV step with TTX: the lowest trace before it ends")
