"""Fig. 7 (p. 11): filled circles, TEA+-injected axon B40 in 100 mM K+. The circle at Vm near
-73 mV overlaps an open triangle and is not read. See _f7.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "disk", "filled circle")
