"""Fig. 2(b), the black dashed 'approx.' (mean-field) curve: log10 <v>* at maximal friction
against log10 k+*. Shared code and calibration in _fig2b.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig2b", os.path.join(os.path.dirname(__file__), "_fig2b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.approx(image, at)
