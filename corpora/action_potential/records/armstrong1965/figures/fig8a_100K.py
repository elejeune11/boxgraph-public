"""Fig. 8a (p. 12): open circles, axon B35 in 100 mM K+, gK against Vm. The circle at Vm = -100
(on the y axis) and those on the x axis are not read. See _f8.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f8.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "a", "ring", "open circle")
