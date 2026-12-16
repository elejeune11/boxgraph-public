"""Fig. 2 G: the tail of inward current after the 2.6 msec pulse."""
import importlib.util
import os

_d = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_fig2", os.path.join(_d, "_fig2.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
_s = importlib.util.spec_from_file_location("_fig2_one", os.path.join(_d, "_fig2_one.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

KEY = "G_tail"


def read(image, at):
    z, s = S.SEEDS[KEY]
    return F.read(image, at, z, s, "record " + KEY.replace("_", " "))
