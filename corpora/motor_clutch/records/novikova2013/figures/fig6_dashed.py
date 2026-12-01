"""Fig. 6: the dashed line (Arrhenius law, Eq. 11). Code in _fig6.py and _axes.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("novikova2013_fig6", os.path.join(os.path.dirname(__file__), "_fig6.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.dashed(image, at)
