"""Fig. 2a (p. 5): filled triangles, instantaneous Na+ current of injected axon B33. See _f2.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f2.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "a", "tri", "filled triangle")
