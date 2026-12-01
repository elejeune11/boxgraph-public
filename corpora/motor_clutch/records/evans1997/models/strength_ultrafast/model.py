# Printed with "~" and no prefactor (p. 13); written with a prefactor of 1. tD in ps.
import math


def run(inputs, settings):
    return {"fstar": math.sqrt(inputs["finf"] * inputs["tD"] * 1e-12 * inputs["rate"])}


def symbolic():
    import sympy as sp
    finf, tD, rate = sp.symbols("finf tD rate", positive=True)
    return {"fstar": sp.sqrt(finf * tD * rate / 10**12)}
