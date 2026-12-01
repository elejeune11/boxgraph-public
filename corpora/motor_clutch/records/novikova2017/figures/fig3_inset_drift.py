"""Fig. 3 inset (PDF p. 3): <v_d> [um/hr] over the 12 h window against d tau_p/dx [hrs/mm], the six black points.

Reading by the shared code in _fig3.py (see its docstring: the inset has no tick marks and is
calibrated on its printed labels; x is logarithmic).
"""
import importlib.util
from pathlib import Path

SPEC = {}


def read(image, at):
    spec = importlib.util.spec_from_file_location("novikova2017_fig3", Path(__file__).with_name("_fig3.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_inset(image, at, SPEC)
