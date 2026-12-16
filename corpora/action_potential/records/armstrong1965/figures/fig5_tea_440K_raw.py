"""Fig. 5 (p. 8): 'x' marks, TEA+-injected axon B37 in 440 mM K+, before leak subtraction. The 'x'
near Vm = 0 sits on the zero line and is not found (it scores no higher than line crossings);
it is left out. See _f5.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f5.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "cross", "'x' mark")
