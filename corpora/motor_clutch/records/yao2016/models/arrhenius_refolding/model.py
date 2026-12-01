# Refolding rate by the Arrhenius law exactly as printed (Methods, p. 10):
#   kf(F) = kf0 exp( int_0^F dxf(F') dF' ),  dxf = x_TS(F) - x_unfolded(F)
# The printed exponent has no kBT: here it is evaluated as the number the integral has in the
# port units (pN*nm). x_TS and x_unfolded use kBT as printed in their own formulas.
import math
import os
import importlib.util

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "_arrhenius_kT", os.path.join(_here, "..", "arrhenius_refolding_kT", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    I = _base.exponent_integral(inputs["F"], inputs["L0"], inputs["Lc"], inputs["A"], inputs["kT"])
    try:
        kf = inputs["kf0"] * math.exp(I)
    except OverflowError:
        kf = float("inf")
    return {"kf": kf}
