"""Fig. 4b (p. 8), Ctgf (specimen 512322162), bottom row, GLIF4 panel: the thin blue line (EV_DM, pairwise explained variance of model and data). See _fig4b.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4b.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, "pair")
