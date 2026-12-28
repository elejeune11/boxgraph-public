# The sustained current of the Vandenberg-Bezanilla model: Eq. A.1 at the steady state of Eqs. A.2-A.9 as printed.
# Outward positive, uA/cm^2.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_vb", Path(__file__).parent.parent / "vb_peak_ina" / "model.py")
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)


def sustained(inputs, printed):
    na = B.NaVB(inputs, printed)
    I = na.current(inputs["V"], na.steady(inputs["V"]))
    return {"I": I, "amplitude": -I}


def run(inputs, settings):
    return sustained(inputs, True)
