"""Fig. 2: the dashed black curve (gamma = 0.1), unstable branch Nu. Code in _fig2b.py, _fig2.py and _axes.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("novikova2013_fig2b", os.path.join(os.path.dirname(__file__), "_fig2b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_branch(image, at, "black")
