# tau_max_p / tau_p = 3.3 * (exp(dv) + exp(-dv)); the code's "+ 1e-7" guard is negligible.
import math


def run(inputs, settings):
    dv = (inputs["V"] - inputs["V_half"]) / inputs["s"]
    two_cosh = math.exp(dv) + math.exp(-dv)
    return {"dv": dv, "two_cosh": two_cosh, "factor": 3.3 * two_cosh}


def symbolic():
    import sympy as sp
    V, V_half, s = sp.symbols("V V_half s", real=True)
    dv = (V - V_half) / s
    two_cosh = sp.exp(dv) + sp.exp(-dv)
    return {"dv": dv, "two_cosh": two_cosh, "factor": sp.Rational(33, 10) * two_cosh}
