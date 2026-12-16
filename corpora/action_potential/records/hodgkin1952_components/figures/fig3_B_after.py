"""Fig. 3 B after the pulse (choline sea water): capacity surge, no tail of ionic current."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, "B", (229, 2750), (2941, 2748), "record B after the pulse")
