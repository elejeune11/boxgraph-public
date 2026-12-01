# Bell's formula for the R3 unfolding rate (Supplementary Eq. F3, p. 44): ku = ku0 exp(F/Fu).
# Units: F and Fu in pN, rates in 1/s.
import math


def run(inputs, settings):
    return {"ku": inputs["ku0"] * math.exp(inputs["F"] / inputs["Fu"])}


def symbolic():
    import sympy as sp
    ku0, Fu, F = sp.symbols("ku0 Fu F", positive=True)
    return {"ku": ku0 * sp.exp(F / Fu)}
