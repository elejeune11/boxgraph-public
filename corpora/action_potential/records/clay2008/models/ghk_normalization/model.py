# GHK[(V-E_K)] = (qV/kT)(exp(q(V-E_K)/kT)-1)/(exp(qV/kT)-1), dimensionless (Eq. 3.3, p. 3; Appendix p. 7).
# At V = 0 the factor tends to exp(-q E_K/kT) - 1. Units: mV throughout; I_o in mA/cm^2.
import math


def ghk(V, EK, kTq):
    u = V / kTq
    if abs(u) < 1e-9:
        return math.exp(-EK / kTq) - 1.0
    return u * (math.exp((V - EK) / kTq) - 1.0) / (math.exp(u) - 1.0)


def run(inputs, settings):
    g = ghk(inputs["V"], inputs["EK"], inputs["kTq"])
    return {"GHK": g, "ratio": inputs["Io"] / g}


def symbolic():
    import sympy as sp
    V, EK, kTq, Io = sp.symbols("V EK kTq Io", real=True)
    g = (V / kTq) * (sp.exp((V - EK) / kTq) - 1) / (sp.exp(V / kTq) - 1)
    return {"GHK": g, "ratio": Io / g}
