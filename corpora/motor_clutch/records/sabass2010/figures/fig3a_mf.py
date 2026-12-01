"""Fig. 3(a), dashed magenta 'Mean field approx. for <v>*': F_D* against v*."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig3a", os.path.join(os.path.dirname(__file__), "_fig3a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_magenta(image, at)
