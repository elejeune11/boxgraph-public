# The p. 3 scheme for V < -60 mV, where the paper takes alpha as virtually zero: a channel that has closed does
# not reopen, so the open states O and O' decay by
#   dO/dt = -(4 beta + kappa) O + l O',   dO'/dt = kappa O - l O'
# and the tail follows the slower eigenvalue of this pair. Rates in 1/ms, V and kT/q in mV.
import math


def run(inputs, settings):
    half = inputs["d"] * inputs["V"] / (2 * inputs["kTq"])
    kappa = inputs["l0"] / inputs["KD"] * inputs["Ko"] * math.exp(-half)
    ell = inputs["l0"] * math.exp(half)
    s = inputs["rate0"] + kappa + ell
    p = inputs["rate0"] * ell
    rate = 2 * p / (s + math.sqrt(s * s - 4 * p))
    return {"rate": rate, "tau": 1 / rate}


def symbolic():
    import sympy as sp
    rate0, KD, l0, Ko, kTq = sp.symbols("rate0 KD l0 Ko kTq", positive=True)
    d, V = sp.symbols("d V", real=True)
    half = d * V / (2 * kTq)
    kappa = l0 / KD * Ko * sp.exp(-half)
    ell = l0 * sp.exp(half)
    s = rate0 + kappa + ell
    p = rate0 * ell
    rate = 2 * p / (s + sp.sqrt(s**2 - 4 * p))
    return {"rate": rate, "tau": 1 / rate}
