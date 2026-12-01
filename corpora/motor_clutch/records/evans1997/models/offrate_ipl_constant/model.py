# Eq. 7 (p. 4): nu/nu0 = g(f) exp[dEb(f)], all in scaled units (energies in kBT, forces in fa).
# f_inf = n Eb is the bare strength (p. 4: "the maximum attraction nEb at xa (= 1)").
import math


def run(inputs, settings):
    f, Eb, n = inputs["f"], inputs["Eb"], inputs["n"]
    finf = n * Eb
    dE = Eb * ((n + 1) * (f / finf) ** (n / (n + 1)) - n * (f / finf))
    lb = math.sqrt(2 * math.pi / ((n + 1) * n * Eb)) * (finf / f) ** ((n + 2) / (2 * (n + 1)))
    return {"nu_ratio": math.exp(dE) / lb}


def symbolic():
    import sympy as sp
    f, Eb, n = sp.symbols("f Eb n", positive=True)
    finf = n * Eb
    dE = Eb * ((n + 1) * (f / finf) ** (n / (n + 1)) - n * (f / finf))
    lb = sp.sqrt(2 * sp.pi / ((n + 1) * n * Eb)) * (finf / f) ** ((n + 2) / (2 * (n + 1)))
    return {"nu_ratio": sp.exp(dE) / lb}
