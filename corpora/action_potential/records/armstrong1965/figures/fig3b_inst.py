"""Fig. 3b (p. 6): filled triangles, instantaneous Na+ current of normal axon B42 (the one on the x axis near -5 mV is not read). See _f3.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f3.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "tri", "filled triangle")
