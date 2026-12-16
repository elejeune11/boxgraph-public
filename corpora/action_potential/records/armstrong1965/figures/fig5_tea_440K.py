"""Fig. 5 (p. 8): filled triangles, TEA+-injected axon B37 in 440 mM K+, leak subtracted. See _f5.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f5.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "tri", "filled triangle")
