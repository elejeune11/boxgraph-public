# The revised membrane (Eqs. 2, 4, 6) with the Vandenberg-Bezanilla sodium current of Appendix A in place of Eq. 5.
# The sodium equations are vb_peak_ina's, as printed; all else is revised_membrane's.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_vb", Path(__file__).parent.parent / "vb_peak_ina" / "model.py")
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)


def simulate(inputs, settings, printed):
    acc = settings["accumulation"]
    m = B.M.Membrane(inputs, B.M.KNx(inputs), B.NaVB(inputs, printed), "ghk", acc)
    return B.M.pulse(m, inputs, settings, acc)


def run(inputs, settings):
    return simulate(inputs, settings, True)
