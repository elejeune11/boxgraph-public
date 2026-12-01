# Bell's model for the unfolding rate (Methods, p. 10): ku(F) = ku0 exp(dxu F / kBT).
# Units: F in pN, dxu in nm, kT in pN*nm, rates in 1/s.
import math


def run(inputs, settings):
    return {"ku": inputs["ku0"] * math.exp(inputs["dxu"] * inputs["F"] / inputs["kT"])}


def symbolic():
    import sympy as sp
    ku0, dxu, F, kT = sp.symbols("ku0 dxu F kT", positive=True)
    return {"ku": ku0 * sp.exp(dxu * F / kT)}
