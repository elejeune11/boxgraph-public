"""Fig. 2: the solid black curve (gamma = 0.1), stable branch Ns. Code in _fig2.py and _axes.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("novikova2013_fig2", os.path.join(os.path.dirname(__file__), "_fig2.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.stable_branch(image, at, "black")
