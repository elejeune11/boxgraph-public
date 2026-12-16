"""Fig. 3b (p. 6): open circles, peak early current of normal axon B42 in ASW. See _f3.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f3.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "ring", "open circle")
