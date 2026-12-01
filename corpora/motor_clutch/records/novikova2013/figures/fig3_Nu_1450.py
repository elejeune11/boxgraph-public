"""Fig. 3: the upper dashed level, Nu for Phi = 1450. Code in _fig3.py and _axes.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("novikova2013_fig3", os.path.join(os.path.dirname(__file__), "_fig3.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_level(image, "Nu_1450")
