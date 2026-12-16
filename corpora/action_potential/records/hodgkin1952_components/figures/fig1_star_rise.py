"""Fig. 1 A*, B*: the rising phase common to both corrected ionic currents, before 0.85 msec."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, "S", (158, 5936), (526, 5791), "A*/B* common rise")
