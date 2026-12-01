"""Fig. 3(b): the two dots marking the parameters of the traces of Fig. 3(c). Calibration in _fig3b.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig3b", os.path.join(os.path.dirname(__file__), "_fig3b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.dots(image)
